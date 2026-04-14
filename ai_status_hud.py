import json
import os
import queue
import sys
import threading
import traceback
import tkinter as tk
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

POLL_MS = 60_000
TIMEOUT = 10

TRANSPARENT = "#010203"
BG         = TRANSPARENT
FG         = "#ffffff"
DIVIDER    = "#ffffff"
ACCENT     = "#ffffff"
FONT_NAME  = ("Tahoma", 8, "bold")
FONT_DIV   = ("Tahoma", 10)

INDICATOR_COLOR = {
    "none":     "#2ecc71",
    "minor":    "#f1c40f",
    "major":    "#e74c3c",
    "critical": "#e74c3c",
    "maintenance": "#3498db",
    "offline":  "#6b6b6b",
}

INDICATOR_SHORT = {
    "none":     "OK",
    "minor":    "DEG",
    "major":    "DOWN",
    "critical": "DOWN",
    "maintenance": "MAINT",
    "offline":  "N/A",
}

COMPONENT_BAD = {
    "degraded_performance", "partial_outage", "major_outage", "under_maintenance"
}

DEFAULT_SERVICES = [
    {"label": "CLAUDE",    "url": "https://status.claude.com/api/v2/summary.json"},
    {"label": "OPENAI",    "url": "https://status.openai.com/api/v2/summary.json"},
    {"label": "CURSOR",    "url": "https://status.cursor.com/api/v2/summary.json"},
    {"label": "GITHUB",    "url": "https://www.githubstatus.com/api/v2/summary.json"},
    {"label": "HF",        "url": "https://status.huggingface.co/api/v2/summary.json"},
    {"label": "REPLICATE", "url": "https://www.replicatestatus.com/api/v2/summary.json"},
]

APP_DIR = os.path.join(
    os.environ.get("APPDATA", os.path.expanduser("~")), "ai_status_hud"
)
SERVICES_FILE = os.path.join(APP_DIR, "services.json")
POS_FILE = os.path.join(APP_DIR, "pos.json")
ERROR_LOG = os.path.join(APP_DIR, "error.log")
STDERR_LOG = os.path.join(APP_DIR, "stderr.log")


def _install_stderr_log():
    try:
        os.makedirs(APP_DIR, exist_ok=True)
        f = open(STDERR_LOG, "a", encoding="utf-8", buffering=1)
        f.write(f"\n=== start {datetime.now().isoformat(timespec='seconds')} ===\n")
        sys.stderr = f
        sys.stdout = f
    except Exception:
        pass


def log_exc(where):
    try:
        os.makedirs(APP_DIR, exist_ok=True)
        with open(ERROR_LOG, "a", encoding="utf-8") as f:
            f.write(f"[{datetime.now().isoformat(timespec='seconds')}] {where}\n")
            f.write(traceback.format_exc() + "\n")
    except Exception:
        pass


def load_services():
    try:
        os.makedirs(APP_DIR, exist_ok=True)
        if not os.path.exists(SERVICES_FILE):
            with open(SERVICES_FILE, "w", encoding="utf-8") as f:
                json.dump(DEFAULT_SERVICES, f, indent=2)
            return list(DEFAULT_SERVICES)
        with open(SERVICES_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        cleaned = []
        for item in data:
            label = str(item.get("label", "")).strip()
            url = str(item.get("url", "")).strip()
            if label and url:
                cleaned.append({"label": label, "url": url})
        return cleaned or list(DEFAULT_SERVICES)
    except Exception:
        log_exc("load_services")
        return list(DEFAULT_SERVICES)


def load_pos():
    try:
        with open(POS_FILE, "r", encoding="utf-8") as f:
            d = json.load(f)
            return int(d["x"]), int(d["y"])
    except Exception:
        return None


def save_pos(x, y):
    try:
        os.makedirs(APP_DIR, exist_ok=True)
        with open(POS_FILE, "w", encoding="utf-8") as f:
            json.dump({"x": x, "y": y}, f)
    except Exception:
        pass


def fetch_one(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "AIStatusHUD/1.0"}
    )
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        data = json.loads(r.read().decode("utf-8"))
    indicator = data.get("status", {}).get("indicator", "none")
    bad = []
    for c in data.get("components", []) or []:
        if c.get("group") or c.get("group_id"):
            continue
        if c.get("status") in COMPONENT_BAD:
            bad.append(c.get("name", "?"))
    return indicator, bad


class HUD:
    def __init__(self, services):
        self.services = services

        self.root = tk.Tk()
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        try:
            self.root.attributes("-transparentcolor", TRANSPARENT)
        except tk.TclError:
            self.root.attributes("-alpha", 0.93)
        self.root.configure(bg=TRANSPARENT)

        self.pad_x = 8
        self.item_pad = 5
        self.h = 24

        self.frame = tk.Frame(self.root, bg=BG)
        self.frame.pack(fill="both", expand=True, padx=self.pad_x)

        self.items = {}
        for i, svc in enumerate(services):
            label = svc["label"]
            if i > 0:
                div = tk.Label(self.frame, text="│", fg=DIVIDER, bg=BG, font=FONT_DIV)
                div.pack(side="left", padx=(self.item_pad, self.item_pad))
                self._bind_drag(div)

            wrap = tk.Frame(self.frame, bg=BG)
            wrap.pack(side="left")

            dot = tk.Canvas(wrap, width=6, height=6, bg=BG,
                            highlightthickness=0, bd=0)
            oval = dot.create_oval(0, 0, 6, 6,
                                   fill=INDICATOR_COLOR["offline"], outline="")
            dot.pack(side="left", padx=(0, 3), pady=(1, 0))

            name_lbl = tk.Label(wrap, text=label, fg=ACCENT, bg=BG, font=FONT_NAME)
            name_lbl.pack(side="left")

            status_lbl = tk.Label(wrap, text="…", fg=FG, bg=BG, font=FONT_NAME)
            status_lbl.pack(side="left", padx=(3, 0))

            for w in (wrap, dot, name_lbl, status_lbl):
                self._bind_drag(w)

            self.items[label] = {
                "dot": dot, "oval": oval,
                "name": name_lbl, "status": status_lbl,
            }

        self._bind_drag(self.frame)

        self.menu = tk.Menu(self.root, tearoff=0)
        self.menu.add_command(label="Refresh now", command=self.trigger_poll)
        self.menu.add_command(label="Edit services…", command=self._edit_services)
        self.menu.add_separator()
        self.menu.add_command(label="Exit", command=self.quit)

        self.root.update_idletasks()
        w = self.frame.winfo_reqwidth() + self.pad_x * 2 + 20

        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        pos = load_pos()
        if pos is None or not (-50 <= pos[0] <= sw - 50 and 0 <= pos[1] <= sh - 20):
            x, y = sw - w - 20, 20
        else:
            x, y = pos
        self.root.geometry(f"{w}x{self.h}+{x}+{y}")

        self.root.protocol("WM_DELETE_WINDOW", self.quit)
        self.root.report_callback_exception = lambda *a: log_exc("tk callback")

        self._queue = queue.Queue()
        self._executor = ThreadPoolExecutor(max_workers=max(2, len(services)))
        self._drain_queue()
        self._keep_on_top()
        self.trigger_poll()

    def _bind_drag(self, widget):
        widget.bind("<Button-1>", self._drag_start)
        widget.bind("<B1-Motion>", self._drag_move)
        widget.bind("<Button-3>", self._menu_popup)

    def _drag_start(self, e):
        self._dx = e.x_root - self.root.winfo_x()
        self._dy = e.y_root - self.root.winfo_y()

    def _drag_move(self, e):
        self.root.geometry(f"+{e.x_root - self._dx}+{e.y_root - self._dy}")

    def _menu_popup(self, e):
        try:
            self.menu.tk_popup(e.x_root, e.y_root)
        finally:
            self.menu.grab_release()

    def _edit_services(self):
        try:
            os.makedirs(APP_DIR, exist_ok=True)
            if not os.path.exists(SERVICES_FILE):
                with open(SERVICES_FILE, "w", encoding="utf-8") as f:
                    json.dump(DEFAULT_SERVICES, f, indent=2)
            os.startfile(SERVICES_FILE)
        except Exception:
            log_exc("edit_services")

    def _keep_on_top(self):
        try:
            self.root.attributes("-topmost", True)
        except Exception:
            pass
        self.root.after(3000, self._keep_on_top)

    def _apply_one(self, label, indicator):
        item = self.items.get(label)
        if not item:
            return
        color = INDICATOR_COLOR.get(indicator, INDICATOR_COLOR["offline"])
        short = INDICATOR_SHORT.get(indicator, indicator.upper())
        item["dot"].itemconfigure(item["oval"], fill=color)
        item["status"].configure(text=short, fg=FG)

    def trigger_poll(self):
        for svc in self.services:
            self._executor.submit(self._fetch_task, svc["label"], svc["url"])
        self.root.after(POLL_MS, self.trigger_poll)

    def _fetch_task(self, label, url):
        try:
            indicator, _bad = fetch_one(url)
        except Exception:
            log_exc(f"fetch {label}")
            indicator = "offline"
        self._queue.put((label, indicator))

    def _drain_queue(self):
        try:
            while True:
                label, indicator = self._queue.get_nowait()
                try:
                    self._apply_one(label, indicator)
                except Exception:
                    log_exc("apply")
        except queue.Empty:
            pass
        except Exception:
            log_exc("drain")
        self.root.after(200, self._drain_queue)

    def quit(self):
        try:
            save_pos(self.root.winfo_x(), self.root.winfo_y())
        except Exception:
            pass
        try:
            self._executor.shutdown(wait=False, cancel_futures=True)
        except Exception:
            pass
        self.root.destroy()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    _install_stderr_log()
    try:
        HUD(load_services()).run()
    except Exception:
        log_exc("main")
        raise
