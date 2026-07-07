# AI 眼镜厨房助手 Web 控制台 V0

这是一个独立的 Web 控制台 V0，放在 OpenSource-Ai-Glasses 仓库的 `apps/web-console-v0/` 下。它只做软件侧流程原型，不依赖眼镜、不依赖树莓派、不依赖 ADB，也不会修改 SDK、examples、src、samples、third_party。

## 当前能做什么

- 在 Mac 本机启动 Flask 后端；
- 电脑浏览器和手机浏览器访问同一个页面；
- 跑 `software_check_only` 三步厨房流程；
- 从 `replay_samples/` 加载样例图片回放；
- 人工确认番茄 + 鸡蛋；
- 记录事件时间线；
- 为每次运行生成 `demo_runs/<timestamp>/` 证据包；
- 保存 `summary.md`；
- 明确标记 `not_real_glasses_demo=true` 和 `hardware_status=offline`。

## 启动

```bash
cd <repo-dir>
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python server.py --host 0.0.0.0 --port 8790
```

本机访问：

```text
http://127.0.0.1:8790/
```

眼镜 TTS 真机测试页：

```text
http://127.0.0.1:8790/tts.html
```

细节功能分支包预览页：

```text
http://127.0.0.1:8790/backlog.html
```

手机访问：

```text
http://<Mac局域网IP>:8790/
```

## 三种模式

| 模式 | 含义 |
| --- | --- |
| `software_check_only` | 纯软件流程检查，没有眼镜和图片也能跑状态机。 |
| `replay` | 使用 `replay_samples/` 或历史 run 图片回放。 |
| `real_agent_pending` | 未来接真实眼镜用；当前只显示等待 agent，不伪造连接。 |

## 为什么不能判定真机成功

当前眼镜返修中，没有 ADB、camera、HUD、TTS、实体键、agentd 真机 WebSocket 验证。因此 summary 固定写：

```text
final_conclusion=MANUAL_DEMO_NOT_TESTED_HARDWARE_OFFLINE
```

禁止写 `MANUAL_DEMO_OK`。

## 眼镜回来后如何接入

这版只预留真实接入口和字段。未来真实链路应由 Windows `demo_backend` / `glasses_sdk_agentd` 接入：

```text
glasses_sdk_agentd -> ws://<Windows_IP>:8790/agent -> demo_backend -> Web 控制台
```

真实图片回传必须标记：

```text
image_source=glasses_capture
websocket_binary_received=true
is_real_glasses_capture=true
```

HUD/TTS/BUTTON_OK 必须来自 agentd 事件或人工真机验收，不能由本地模拟代替。

## TTS 真机测试

新增独立页面 `static/tts.html`，不覆盖主控制台。它用于测试眼镜端 TTS：

- 开机语音流程；
- 网络连接正常；
- 厨房智能体已连接；
- 开始做菜演示；
- 盐在左边；
- 已找到盐；
- 可能糊锅；
- Demo 完成。

后端接口：

```text
GET  /api/v1/glasses/tts/presets
POST /api/v1/glasses/tts
POST /api/v1/glasses/tts/boot_sequence
GET  /api/v1/kitchen/map
POST /api/v1/kitchen/object_guidance
```

`/api/v1/kitchen/object_guidance` 用于把 backlog 报告里的“视野外找调料”先落成可测接口。例如当前画面只有锅、锅铲、番茄，当前步骤需要盐，接口会返回：

```json
{
  "in_view": false,
  "direction": "left",
  "hud_text": "盐在左边",
  "tts_event_key": "object.salt.left"
}
```

如果默认路径找不到 SDK 示例程序，可以启动前指定：

```bash
export GLASSES_TTS_COMMAND=/path/to/audio_play_example
python server.py --host 0.0.0.0 --port 8790
```

验收标准：

- 页面按钮点击后，声音必须从真实眼镜出来；
- 如果 `audio_play_example`、`ai_audio` 或 socket 不可用，接口返回 `sent_to_glasses=false` 和错误原因；
- 不能使用浏览器本地语音替代眼镜 TTS。

## Backlog 细节功能分支包

新增独立页面 `static/backlog.html`，用于把报告里的细节功能先做成可点 demo，不覆盖队友正在改的主控制台。

已落地的独立接口：

```text
GET  /api/v1/backlog/features
POST /api/v1/backlog/step_status
POST /api/v1/backlog/safety_check
POST /api/v1/backlog/recovery
POST /api/v1/backlog/multidish
```

当前包含：

- 厨房地图；
- 视野外调料提示；
- 当前步骤判断；
- 安全与救场提醒；
- 打断后恢复；
- 多道菜调度。

整合建议：

- 不要直接覆盖队友已经改过的 `static/index.html`；
- 先把 `backlog_features.py`、`kitchen_guidance.py`、`tts_voice.py` 和 `server.py` 里的新增 API 合进去；
- 再把 `backlog.html` / `backlog.js` 里的按钮逻辑迁到他的新控制台页面；
- 真机验收时仍以眼镜 HUD/TTS/实体键/画面回传为准。
