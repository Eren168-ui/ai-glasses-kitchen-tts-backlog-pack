# WEB_CONSOLE_V0_RUNBOOK

## 1. 启动后端

```bash
cd "/Users/Openclawworkspace/Documents/物联网大赛/OpenSource-Ai-Glasses/apps/web-console-v0"
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python server.py --host 0.0.0.0 --port 8790
```

## 2. 打开页面

本机：

```text
http://127.0.0.1:8790/
```

手机：

```text
http://<Mac局域网IP>:8790/
```

Mac 和手机需要在同一个局域网中。

## 3. 切换模式

页面顶部有三个模式：

- `software_check_only`
- `replay`
- `real_agent_pending`

当前眼镜不在手，建议只跑前两个模式。

## 4. 跑 software_check_only

1. 点击 `software_check_only`。
2. 点击 `开始厨房 Demo`。
3. 点击 `人工确认：番茄 + 鸡蛋`。
4. 依次点击 `发送 Step 1`、`模拟 BUTTON_OK 1`。
5. 依次点击 `发送 Step 2`、`模拟 BUTTON_OK 2`。
6. 依次点击 `发送 Step 3`、`模拟 BUTTON_OK 3`。
7. 点击 `结束 DEMO_DONE`。
8. 点击 `保存 summary`。

## 5. 跑 replay

1. 把图片放入 `replay_samples/`，例如 `tomato_egg_sample.jpg`。
2. 点击 `replay`。
3. 点击 `开始厨房 Demo`。
4. 点击 `加载样例图片`。
5. 按 software_check_only 的步骤继续跑完整流程。

如果没有图片，页面会显示占位，不会伪造图片。

## 6. 查看 demo_runs

每次点击 `开始厨房 Demo` 都会生成：

```text
demo_runs/<timestamp>/
```

关键文件：

- `events.jsonl`
- `run.log`
- `summary.md`
- `capture_step1.jpg`，仅当加载 replay 图片后存在

## 7. 手机浏览器访问

启动后端时必须使用：

```bash
python server.py --host 0.0.0.0 --port 8790
```

然后用手机打开：

```text
http://<Mac局域网IP>:8790/
```

页面是响应式布局，手机端会自动变成单列大按钮。
