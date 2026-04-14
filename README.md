# AI Status HUD

> A transparent desktop HUD that tells you **live** whether Claude, ChatGPT, Cursor, GitHub, Hugging Face or Replicate is down — so you know it's not your network.

![demo](demo.gif)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![Platform](https://img.shields.io/badge/platform-windows-lightgrey.svg)

一行透明 HUD，飘在桌面最前端。60 秒轮询，彩色圆点即时反映每个服务的健康度。
[中文说明](README.zh-CN.md) · [Changelog](#roadmap)

```
● CLAUDE OK │ ● OPENAI DEG │ ● CURSOR OK │ ● GITHUB OK │ ● HF OK │ ● REPLICATE OK
```

---

## Why

Every AI user has asked this question at least once a week:

> Is Claude broken, or is it me?

Opening six status pages in six tabs is annoying. AI Status HUD puts them all on one pixel-thin bar you can glance at in 200ms.

## Features

- **Transparent HUD** — no window chrome, no title bar, background is truly transparent (Windows `-transparentcolor`).
- **Always on top** — floats above any fullscreen app.
- **Zero dependencies** — pure Python stdlib (`tkinter` + `urllib` + `queue`). No pip install.
- **Single file** — ~250 lines of Python, read it in a coffee.
- **Customizable** — add any Statuspage.io-compatible service via `services.json`.
- **Concurrent polling** — one slow/broken endpoint never blocks the others.
- **Drag to move, right-click to configure** — position is remembered across restarts.

## Monitored out of the box

| Label | Service | Endpoint |
| --- | --- | --- |
| CLAUDE | Anthropic (Claude API + Claude Code) | status.claude.com |
| OPENAI | OpenAI (ChatGPT + API) | status.openai.com |
| CURSOR | Cursor IDE | status.cursor.com |
| GITHUB | GitHub (incl. Copilot) | www.githubstatus.com |
| HF | Hugging Face | status.huggingface.co |
| REPLICATE | Replicate | www.replicatestatus.com |

## Indicator states

| Dot | Text | Meaning |
| --- | --- | --- |
| 🟢 | OK | Operational |
| 🟡 | DEG | Minor / degraded |
| 🔴 | DOWN | Major or critical outage |
| 🔵 | MAINT | Scheduled maintenance |
| ⚪ | N/A | Status API unreachable |

## Quickstart

Requires **Python 3.8+** with `tkinter` (ships with the official python.org installer on Windows).

```bash
git clone https://github.com/Hockwang/ai-status-hud.git
cd ai-status-hud
```

Then double-click **`run.vbs`**. That's it. The HUD appears at the top of your screen.

> For debugging (console visible), use `debug.bat`.

## Customize

Right-click the HUD → **Edit services…** opens `%APPDATA%\ai_status_hud\services.json`:

```json
[
  {"label": "CLAUDE",    "url": "https://status.claude.com/api/v2/summary.json"},
  {"label": "OPENAI",    "url": "https://status.openai.com/api/v2/summary.json"},
  {"label": "MYBOX",     "url": "https://status.example.com/api/v2/summary.json"}
]
```

Add any service that exposes a Statuspage.io `/api/v2/summary.json` endpoint.
Restart the HUD to pick up changes.

## Autostart on Windows

Win+R → `shell:startup` → drop a shortcut to `run.vbs` in that folder.

## How it works

- **Transparent background** — Windows-only `attributes("-transparentcolor", "#010203")`. Pixels in that color become fully transparent (and click-through). Near-black is chosen so white anti-aliased edges don't produce a color fringe.
- **Thread-safe UI** — background `urllib` calls run in a `ThreadPoolExecutor`; results are posted to a `queue.Queue`; the Tk main thread drains it via `after(200, ...)`. **Never** call `root.after()` from a worker thread — Tcl/Tk is not thread-safe and will silently crash pythonw.
- **Always-on-top guard** — `-topmost` is re-asserted every 3 s to survive focus changes.
- **Position persisted** to `%APPDATA%\ai_status_hud\pos.json`.

## Platform support

| OS | Status |
| --- | --- |
| Windows 10 / 11 | ✅ Fully supported |
| macOS | ❌ Not yet (no `-transparentcolor` in Tk on macOS — needs PyQt rewrite) |
| Linux | ❌ Not yet (same reason) |

Cross-platform support is on the roadmap. PRs welcome.

## Roadmap

- [ ] Hover tooltip: show which sub-component is degraded
- [ ] Native macOS / Linux build (PyQt, transparent frameless window)
- [ ] Support for non-Statuspage.io sources (Google Cloud Status, custom webhook)
- [ ] Optional compact vertical layout for portrait monitors
- [ ] System tray icon + "hide HUD" toggle

## Troubleshooting

Logs: `%APPDATA%\ai_status_hud\` → `error.log`, `stderr.log`.

If the window doesn't appear, run `debug.bat` — it launches with a console so you can see the traceback.

## License

MIT © contributors. See [LICENSE](LICENSE).
