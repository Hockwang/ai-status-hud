# AI Status HUD

> 一条透明桌面横条，实时显示 Claude / ChatGPT / Cursor / GitHub / Hugging Face / Replicate 的状态 —— 一眼判断是 AI 挂了还是你网络挂了。

![demo](demo.gif)

[English](README.md) · 中文

```
● CLAUDE OK │ ● OPENAI DEG │ ● CURSOR OK │ ● GITHUB OK │ ● HF OK │ ● REPLICATE OK
```

---

## 为什么做这个

重度 AI 用户每周都要问一次：

> 是 Claude 挂了，还是我自己的问题？

打开 6 个 status 页签太麻烦。AI Status HUD 把所有服务压到一条透明横条上，扫一眼 200ms 出结果。

## 特性

- **真透明 HUD** — 无标题栏、无窗口边框，Windows `-transparentcolor` 实现真透明
- **永远置顶** — 盖在任何全屏应用之上
- **零依赖** — 纯 Python 标准库（`tkinter` + `urllib` + `queue`），不用 pip install
- **单文件** — 约 250 行代码
- **可自定义** — 任何兼容 Statuspage.io 的服务都能通过 `services.json` 加进来
- **并发拉取** — 某个站点挂了或慢了，不影响其他
- **拖拽移动 / 右键配置** — 位置自动记忆

## 默认监控的服务

| 简称 | 服务 | 域名 |
| --- | --- | --- |
| CLAUDE | Anthropic（Claude API + Claude Code） | status.claude.com |
| OPENAI | OpenAI（ChatGPT + API） | status.openai.com |
| CURSOR | Cursor IDE | status.cursor.com |
| GITHUB | GitHub（含 Copilot） | www.githubstatus.com |
| HF | Hugging Face | status.huggingface.co |
| REPLICATE | Replicate | www.replicatestatus.com |

## 状态说明

| 圆点 | 文字 | 含义 |
| --- | --- | --- |
| 🟢 | OK | 正常 |
| 🟡 | DEG | 降级 |
| 🔴 | DOWN | 严重故障 |
| 🔵 | MAINT | 计划维护 |
| ⚪ | N/A | status API 连不上 |

## 快速开始

需要 **Python 3.8+**（Windows 官方安装包自带 tkinter）。

```bash
git clone https://github.com/Hockwang/ai-status-hud.git
cd ai-status-hud
```

然后**双击 `run.vbs`**。完事。横条出现在屏幕顶部。

> 想看报错用 `debug.bat`（带控制台）。

## 自定义服务

右键 HUD → **Edit services…** 打开 `%APPDATA%\ai_status_hud\services.json`：

```json
[
  {"label": "CLAUDE",    "url": "https://status.claude.com/api/v2/summary.json"},
  {"label": "OPENAI",    "url": "https://status.openai.com/api/v2/summary.json"},
  {"label": "MYBOX",     "url": "https://status.example.com/api/v2/summary.json"}
]
```

任何暴露 `/api/v2/summary.json`（Statuspage.io 标准端点）的服务都能加。改完重启 HUD 生效。

## 开机自启

Win+R 输入 `shell:startup`，把 `run.vbs` 的快捷方式拖进去。

## 技术要点

- **透明背景**：Windows 专属 `attributes("-transparentcolor", "#010203")`。该颜色像素完全透明且点击穿透；选接近黑色是为了避免白字抗锯齿产生彩色边缘。
- **线程安全**：后台 `urllib` 在 `ThreadPoolExecutor` 里跑，结果 `queue.put`，主线程 `after(200, ...)` 取。**绝不**跨线程调 `root.after()` —— Tcl/Tk 非线程安全，pythonw 下会静默崩溃。
- **置顶守护**：每 3 秒重新 `-topmost`，避免焦点切换后被盖住。
- **位置持久化**：`%APPDATA%\ai_status_hud\pos.json`。

## 平台支持

| 系统 | 状态 |
| --- | --- |
| Windows 10 / 11 | ✅ 完全支持 |
| macOS | ❌ 暂不支持（Tk 没有 `-transparentcolor`，需 PyQt 重写） |
| Linux | ❌ 暂不支持（同上） |

跨平台在 roadmap 上，欢迎 PR。

## Roadmap

- [ ] 悬停 tooltip：显示具体哪个子组件降级
- [ ] macOS / Linux 原生版（PyQt + 无边框透明窗口）
- [ ] 支持非 Statuspage.io 的数据源（Google Cloud Status、自定义 webhook）
- [ ] 竖屏模式
- [ ] 系统托盘图标 + 隐藏切换

## 排障

日志目录：`%APPDATA%\ai_status_hud\` → `error.log` / `stderr.log`。

窗口不出现时双击 `debug.bat`，带控制台能看到报错。

## License

MIT
