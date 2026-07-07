# WEB_CONSOLE_V0_IMPLEMENTATION_REPORT

生成时间：2026-07-02

## 1. 新增文件

```text
apps/web-console-v0/server.py
apps/web-console-v0/requirements.txt
apps/web-console-v0/README.md
apps/web-console-v0/static/index.html
apps/web-console-v0/static/app.js
apps/web-console-v0/static/style.css
apps/web-console-v0/replay_samples/README.md
apps/web-console-v0/docs/WEB_CONSOLE_V0_RUNBOOK.md
apps/web-console-v0/docs/INTEGRATION_NOTES.md
apps/web-console-v0/reports/WEB_CONSOLE_V0_IMPLEMENTATION_REPORT.md
```

自测生成证据包：

```text
apps/web-console-v0/demo_runs/20260702_172935/
apps/web-console-v0/demo_runs/20260702_173007/
```

## 2. 修改文件

仅在 `apps/web-console-v0/` 内新增和修改文件。没有修改 `SDK/`、`examples/`、`src/`、`samples/`、`third_party/`。

## 3. 如何启动

```bash
cd "/Users/Openclawworkspace/Documents/物联网大赛/OpenSource-Ai-Glasses/apps/web-console-v0"
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python server.py --host 0.0.0.0 --port 8790
```

## 4. 如何访问

```text
http://127.0.0.1:8790/
http://<Mac局域网IP>:8790/
```

## 5. 当前支持功能

- `software_check_only`、`replay`、`real_agent_pending` 三种模式；
- 厨房三步状态机；
- 人工确认番茄 + 鸡蛋；
- replay 图片加载入口；
- 事件时间线；
- 后端日志展示；
- 证据包状态展示；
- summary 保存与预览；
- 手机端单列布局与大按钮；
- API：`/api/health`、`/api/state`、`/api/mode`、`/api/start_demo`、`/api/load_replay_image`、`/api/manual_confirm`、`/api/send_step`、`/api/simulate_button`、`/api/demo_done`、`/api/save_summary`、`/api/reset`、`/api/events`、`/api/runs`、`/api/runs/<run_id>/summary`、`/api/runs/<run_id>/image`。

## 6. 当前不支持真机

当前没有眼镜真机，因此没有验证：

- ADB；
- camera；
- HUD；
- TTS；
- 实体按键；
- agentd WebSocket；
- WebSocket binary 图片回传。

summary 固定写：

```text
final_conclusion=MANUAL_DEMO_NOT_TESTED_HARDWARE_OFFLINE
```

## 7. 眼镜回来后怎么接

未来真实链路应接 Windows 后端：

```text
glasses_sdk_agentd -> ws://<Windows_IP>:8790/agent -> demo_backend -> Web 控制台
```

真实图片回传后应写：

```text
image_source=glasses_capture
is_real_glasses_capture=true
websocket_binary_received=true
```

HUD/TTS/BUTTON_OK 应来自 agentd 事件或人工真机验收，不应沿用当前本机模拟事件。

## 8. 自测结果

已完成软件侧自测：

```text
/api/health: ok
/api/state: ok
software_check_only: ok
三步流程: ok
summary 保存: ok
events.jsonl 存在: ok
summary.md 存在: ok
summary 包含 MANUAL_DEMO_NOT_TESTED_HARDWARE_OFFLINE: ok
summary 不包含 MANUAL_DEMO_OK: ok
桌面页面打开: ok
手机宽度页面打开: ok
```

最新通过 run：

```text
apps/web-console-v0/demo_runs/20260702_173007/
```

## 9. 风险

- 当前 `real_agent_pending` 只是占位模式，不是真实 agentd 接入；
- `replay_samples/` 默认只有说明文件，没有内置图片，用户需要自行放入样例图；
- 当前 V0 不含 WebSocket server 实现，真实接入时应和 Windows `demo_backend` 合并或替换后端；
- 人工确认只记录用户看图确认，不是自动视觉识别。

## 10. 后续建议

1. 眼镜回来前继续用 `software_check_only` 跑流程和页面排练。
2. 把番茄鸡蛋样例图放入 `replay_samples/` 后跑 `replay`。
3. 眼镜回来后先做充电、开机、ADB、Wi-Fi、agentd、camera、HUD、TTS、button 回归，再考虑把 V0 UI 接到真实 Windows 后端。
