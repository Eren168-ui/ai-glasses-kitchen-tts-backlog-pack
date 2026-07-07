# 给队友 Codes/Codex 的整合 Prompt

你现在要把“AI 眼镜厨房助手 Web 控制台”的独立功能分支包整合进你当前正在改的控制台。注意：不要整页覆盖你已经改过的主控制台页面，优先按模块合并。

请先阅读这些文件：

```text
README.md
docs/INTEGRATION_NOTES.md
reports/WEB_CONSOLE_V0_IMPLEMENTATION_REPORT.md
reports/WEB_CONSOLE_FINE_GRAINED_FEATURE_BACKLOG.md
reports/TTS_VOICE_COPY_AND_INTEGRATION_PLAN.md
```

如果你 clone 到的是这个独立交接仓库，下面所有 `apps/web-console-v0/...` 都对应当前仓库根目录下的同名文件。

需要合并的后端模块：

```text
apps/web-console-v0/tts_voice.py
apps/web-console-v0/kitchen_guidance.py
apps/web-console-v0/backlog_features.py
```

需要从 `server.py` 合并的 API：

```text
GET  /api/v1/glasses/tts/presets
POST /api/v1/glasses/tts
POST /api/v1/glasses/tts/boot_sequence
GET  /api/v1/kitchen/map
POST /api/v1/kitchen/object_guidance
GET  /api/v1/backlog/features
POST /api/v1/backlog/step_status
POST /api/v1/backlog/safety_check
POST /api/v1/backlog/recovery
POST /api/v1/backlog/multidish
```

可参考但不要强制覆盖的前端页面：

```text
apps/web-console-v0/static/tts.html
apps/web-console-v0/static/tts.js
apps/web-console-v0/static/backlog.html
apps/web-console-v0/static/backlog.js
```

整合要求：

1. 不要覆盖现有 `static/index.html`、`static/app.js`、`static/style.css`，除非你已经确认没有本地改动。
2. 把 TTS 按钮迁到当前主控制台的合适位置。
3. 把 backlog 细节 demo 迁到当前主控制台的“细节功能”或“真机测试”区域。
4. 所有 TTS 必须走真实眼镜端 `ai_audio` / `audio_play_example`，不能用浏览器本地语音。
5. 如果真机命令不存在，必须显示 `sent_to_glasses=false` 和失败原因，不能假装成功。
6. 真机启动前可设置：

```bash
export GLASSES_TTS_COMMAND=/path/to/audio_play_example
python server.py --host 0.0.0.0 --port 8790
```

真机验收标准：

1. 点击“开机语音流程”，眼镜真实播报：深圳北理莫斯科大学 AI 眼镜厨房助手已启动。
2. 点击“盐在左边”，眼镜真实播报：盐不在当前画面里，请往左手边调料区看。
3. 点击“可能糊锅”，眼镜真实播报安全提醒，并且 `force=true`。
4. summary 或事件日志里必须记录 `sent_to_glasses=true/false`。
5. 如果声音从电脑出来，不算通过；必须从眼镜出来。

整合后请运行：

```bash
cd <repo-dir>
./.venv/bin/python -m unittest discover -s tests -p 'test_*.py'
python server.py --host 0.0.0.0 --port 8790
```

然后打开：

```text
http://<本机IP>:8790/tts.html
http://<本机IP>:8790/backlog.html
```

最后说明：

- 合并了哪些文件；
- 哪些接口可用；
- 哪些按钮已经接到真眼镜；
- 哪些还只是网页预演；
- 真机 TTS 是否真的从眼镜播出。
