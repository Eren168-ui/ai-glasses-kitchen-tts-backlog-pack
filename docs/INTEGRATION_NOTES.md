# INTEGRATION_NOTES

当前 V0 是 Mac 本机软件侧控制台和流程原型，不是真机后端。

## 未来真实接入方向

1. 真机 `glasses_sdk_agentd` 应连接 Windows 后端，不应连接 Mac 本机 `127.0.0.1`。
2. 未来 WebSocket 地址应是：

```text
ws://<Windows_IP>:8790/agent
```

3. 真实图片回传时必须写：

```text
image_source=glasses_capture
is_real_glasses_capture=true
websocket_binary_received=true
```

4. 如果图片只是 replay 或本地样例，必须写：

```text
image_source=replay_sample
is_real_glasses_capture=false
websocket_binary_received=false
not_real_glasses_demo=true
```

5. HUD/TTS/BUTTON_OK 应来自 agentd 事件或人工真机验收：

- HUD 真实显示后，才能勾选“我戴着眼镜看到了 HUD”；
- TTS 真实听到后，才能勾选“我戴着眼镜听到了 TTS”；
- 实体键真实推进后，才能勾选“我按实体键后流程进入下一步”。

6. 真机人工验收完成前，禁止写：

```text
MANUAL_DEMO_OK
```

7. 当前本机 V0 的 summary 固定写：

```text
final_conclusion=MANUAL_DEMO_NOT_TESTED_HARDWARE_OFFLINE
```

## 不要把当前 V0 当成真机验证

当前 V0 没有调用 ADB，没有连接眼镜，没有验证 camera/HUD/TTS/button/agentd。它只证明 Web 控制台、状态机、事件记录和证据包流程能工作。
