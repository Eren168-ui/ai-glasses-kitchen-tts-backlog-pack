# AI 眼镜厨房助手 TTS 系统语音文案与接入建议

生成时间：2026-07-07  
扫描范围：`/Users/Openclawworkspace/Documents/物联网大赛`  
用途：给队友后续接真实眼镜 TTS 时使用，替换默认系统播报，让比赛现场听起来是一套完整的“深圳北理莫斯科大学 AI 眼镜厨房助手”。

## 1. 先说结论

这套 TTS 不应该只做“测试播报成功”。它应该变成产品体验的一部分：开机、联网、进入厨房助手、开始扫描、识别步骤、找调料、安全提醒、完成 Demo，每一个关键节点都要有我们自己的短语音。

推荐口径：

```text
我们基于开源 AI 眼镜硬件和 SDK，完成了厨房现场智能体的二次开发，包括步骤识别、厨房地图、HUD 提示和 TTS 语音交互流程。
```

不推荐口径：

```text
整副眼镜、底层系统、SDK、所有服务都是我们从零手搓。
```

原因很简单：资料里已经明确 SDK、`ai-core`、`display-service`、`ai_audio` 是开源项目提供的能力。比赛时可以强调我们自研的是“厨房场景智能体、控制台、流程编排、语音文案、真实硬件联调”，不要虚假承诺底层硬件全自研。

## 2. 现有资料里和 TTS 相关的依据

本轮重点看了这些资料：

| 文件 | 和 TTS 的关系 |
|---|---|
| `OpenSource-Ai-Glasses/README.zh.md` | SDK 核心功能里明确有音频播放、TTS、录音、显示提交、文本事件监听 |
| `OpenSource-Ai-Glasses/SDK/ai_glass_sdk/docs/Audio_Client_API.md` | 说明 TTS 文本转语音、音量、缓存、强制打断播放 |
| `OpenSource-Ai-Glasses/SDK/ai_glass_sdk/include/ai_audio.h` | 提供 `ai_audio_play_tts`、`ai_audio_play_tts_simple`、`ai_audio_play_toast`、`ai_audio_play_toast_text` |
| `OpenSource-Ai-Glasses/SDK/ai_glass_sdk/examples/audio_play_example/README.md` | 已有命令行 TTS 示例：`./audio_play_example -t "你好，欢迎使用AI语音助手"` |
| `硬件编程/ai_glasses_raspberry_cloud_mvp/docs/09_真实眼镜SDK接入验收清单.md` | 后续真机要验证 `ai_audio` 的 PCM 播放、TTS 播报、录音和资源控制 |
| `硬件编程/ai_glasses_raspberry_cloud_mvp/docs/10_硬件到手后总验收清单.md` | 最终链路必须回到真实眼镜显示或语音播报 |
| `WEB_CONSOLE_FINE_GRAINED_FEATURE_BACKLOG.md` | 已把 HUD/TTS/实体键/画面回传列为最终硬件证据 |

现有 SDK 已经给了最小 TTS 命令：

```bash
cd OpenSource-Ai-Glasses/SDK/ai_glass_sdk/examples/audio_play_example
make
./audio_play_example -t "深圳北理莫斯科大学 AI 眼镜厨房助手已启动" -v 85 -F
```

`-F` 表示强制打断当前播报，适合开机、警告、安全提醒。普通步骤提示不要总是 `-F`，否则会显得乱。

## 3. TTS 设计原则

1. 每句尽量短，眼镜播报不是老师汇报，不要长篇介绍。
2. 开机和 Demo 开始可以带学校名，做菜过程中少说学校名，避免打扰。
3. 普通提示用温和语气，安全提醒用明确命令。
4. 语音和 HUD 要一致：TTS 说什么，HUD 至少显示关键短句。
5. 所有播报都要在 Web 控制台记录：`tts_text`、`tts_sent`、`tts_result`、`timestamp`。
6. 现场不要出现 SDK 默认文案，比如“你好，欢迎使用AI语音助手”“系统初始化完成，准备就绪”。

## 4. 推荐语音包：系统启动阶段

| 场景 | 推荐 TTS | HUD 短文案 | 播放方式 |
|---|---|---|---|
| 设备开机 | 深圳北理莫斯科大学 AI 眼镜厨房助手已启动。 | 厨房助手启动 | `force=true` |
| 音频服务可用 | 语音提示已就绪。 | TTS 就绪 | `queue` |
| 显示服务可用 | 眼镜显示已连接。 | HUD 就绪 | `queue` |
| 网络连接成功 | 网络连接正常，正在连接厨房智能体服务。 | 网络正常 | `queue` |
| 云端/本地服务连接成功 | 厨房智能体已连接，可以开始做菜演示。 | 智能体已连接 | `queue` |
| 进入 Demo | 已进入厨房做菜模式。请把锅具保持在视野中央。 | 做菜模式 | `force=true` |

推荐开机连播版本：

```text
深圳北理莫斯科大学 AI 眼镜厨房助手已启动。
网络连接正常。
厨房智能体已连接，可以开始做菜演示。
```

不要太长。学校介绍放一次就够，后面进入实际功能。

## 5. 推荐语音包：做饭前准备

| 场景 | 推荐 TTS | HUD 短文案 |
|---|---|---|
| 开始厨房扫描 | 正在记住厨房里的调料和工具位置。 | 扫描厨房 |
| 扫描完成 | 已记住盐、生抽、锅铲和盘子的位置。 | 厨房地图完成 |
| 导入菜谱 | 菜谱步骤已生成，我会按步骤提醒你。 | 步骤已生成 |
| 导入视频菜谱 | 已从视频中拆出做菜步骤。 | 视频步骤完成 |
| 开始识别画面 | 正在读取眼前画面，请看向操作区域。 | 识别画面 |
| 画面太偏 | 请稍微低头，让锅进入画面中央。 | 看向锅具 |
| 画面太暗 | 当前画面偏暗，请调整光线或靠近一点。 | 画面偏暗 |

## 6. 推荐语音包：番茄炒蛋主流程

| 步骤 | 推荐 TTS | HUD 短文案 |
|---|---|---|
| 准备食材 | 请准备番茄、鸡蛋、盐和食用油。 | 准备食材 |
| 打蛋 | 请把鸡蛋打散，可以加入少量盐。 | 打散鸡蛋 |
| 切番茄 | 请把番茄切成小块，注意手指向内收。 | 切番茄 |
| 热锅 | 现在中火热锅，准备倒油。 | 中火热锅 |
| 倒油 | 加入约一汤勺食用油。 | 倒油 |
| 炒鸡蛋 | 倒入蛋液，刚凝固就可以盛出。 | 炒鸡蛋 |
| 盛出鸡蛋 | 请先把鸡蛋盛出，避免炒老。 | 盛出鸡蛋 |
| 炒番茄 | 倒入番茄，中小火翻炒到出汁。 | 炒番茄 |
| 加盐 | 现在可以加盐，先加约半勺。 | 加盐 |
| 倒回鸡蛋 | 把鸡蛋倒回锅里，翻炒均匀。 | 倒回鸡蛋 |
| 出锅 | 可以关火出锅了。 | 出锅 |
| 完成 | 本次厨房助手演示完成。 | Demo 完成 |

## 7. 推荐语音包：视野外调料提示

这是最应该优先做的亮点，因为它最能体现“眼镜看到用户视野，而不是普通电脑分析视频”。

| 场景 | 推荐 TTS | HUD 短文案 |
|---|---|---|
| 需要盐但没看到 | 盐不在当前画面里，请往左手边调料区看。 | 盐在左边 |
| 需要生抽但没看到 | 生抽不在当前画面里，请看右手边第二个深色瓶子。 | 生抽在右边 |
| 需要盘子但没看到 | 盘子在正前方架子上，请抬头看一下。 | 盘子在前方 |
| 用户转头后找到 | 已找到盐，现在加入约半勺。 | 已找到盐 |
| 仍然没找到 | 还没有看到盐，请再往左一点。 | 再往左 |

网页控制台要记录：

```json
{
  "event": "object_guidance",
  "required_object": "salt",
  "in_view": false,
  "known_location": "左手边调料区",
  "hud_text": "盐在左边",
  "tts_text": "盐不在当前画面里，请往左手边调料区看。",
  "tts_sent_to_glasses": true
}
```

## 8. 推荐语音包：异常和安全提醒

安全提醒必须比普通步骤优先，必要时使用 `force=true` 打断当前播报。

| 场景 | 推荐 TTS | HUD 短文案 | 播放方式 |
|---|---|---|---|
| 刀具风险 | 请慢一点，手指向内收再切。 | 注意刀具 | `force=true` |
| 热油风险 | 锅里可能有水，请先擦干再倒油。 | 先擦干锅 | `force=true` |
| 加热过久 | 已经加热较久，请准备下锅或调小火。 | 加热过久 | `force=true` |
| 可能糊锅 | 可能加热过久，请马上翻炒或关小火。 | 防止糊锅 | `force=true` |
| 离开灶台 | 请确认炉火是否需要关闭。 | 检查炉火 | `force=true` |
| 步骤不确定 | 我不确定当前步骤，请把锅看清楚一点。 | 重新识别 | `queue` |
| 识别失败 | 当前画面不清楚，请重新对准操作区域。 | 画面不清楚 | `queue` |

## 9. 推荐语音包：人工确认和按键交互

| 场景 | 推荐 TTS | HUD 短文案 |
|---|---|---|
| 询问是否完成 | 这一步完成了吗？按确认键继续。 | 是否完成 |
| 用户确认 | 已确认，进入下一步。 | 下一步 |
| 用户否认 | 好的，我继续观察当前步骤。 | 继续观察 |
| 用户要求重复 | 我再重复一遍当前提示。 | 重复提示 |
| 用户要求上一步 | 已回到上一步。 | 上一步 |
| 用户要求暂停 | 已暂停做菜指导。 | 已暂停 |
| 用户恢复 | 已恢复。你刚才做到炒番茄这一步。 | 已恢复 |

## 10. 推荐语音包：比赛演示专用

这些文案适合现场 demo，不建议平时一直播。

| 节点 | 推荐 TTS |
|---|---|
| 比赛开场 | 深圳北理莫斯科大学厨房智能眼镜 Demo 开始。 |
| 真机链路确认 | 眼镜、网络、语音和显示链路已连接。 |
| 视频测试模式 | 当前进入第一视角视频测试模式。 |
| 真厨房模式 | 当前进入真实厨房操作模式。 |
| 证据记录 | 本次识别和提示结果已记录。 |
| Demo 成功 | Demo 完成，眼镜端已收到显示和语音反馈。 |
| Demo 失败兜底 | 当前链路未完全连接，请检查网络和眼镜服务。 |

## 11. 文案分级建议

建议代码里不要散落写死中文，而是做一个语音字典，例如：

```json
{
  "boot.ready": {
    "level": "system",
    "tts": "深圳北理莫斯科大学 AI 眼镜厨房助手已启动。",
    "hud": "厨房助手启动",
    "force": true,
    "cache": true
  },
  "network.ok": {
    "level": "system",
    "tts": "网络连接正常，正在连接厨房智能体服务。",
    "hud": "网络正常",
    "force": false,
    "cache": true
  },
  "object.salt.left": {
    "level": "task",
    "tts": "盐不在当前画面里，请往左手边调料区看。",
    "hud": "盐在左边",
    "force": false,
    "cache": true
  },
  "safety.burn_risk": {
    "level": "safety",
    "tts": "可能加热过久，请马上翻炒或关小火。",
    "hud": "防止糊锅",
    "force": true,
    "cache": true
  }
}
```

推荐分级：

| 级别 | 用途 | 是否打断 |
|---|---|---|
| `system` | 开机、网络、服务状态 | 关键节点打断 |
| `task` | 普通做菜步骤 | 不打断 |
| `confirm` | 需要用户确认 | 不打断或轻打断 |
| `warning` | 可能出错 | 视情况打断 |
| `safety` | 安全风险 | 必须打断 |

## 12. 队友实现时的最低要求

队友那边不要只做“控制台显示 TTS 文案”。必须真的调用眼镜端 TTS。

最低验收：

1. 真眼镜上运行 `audio_play_example -t "深圳北理莫斯科大学 AI 眼镜厨房助手已启动" -v 85 -F`，能听到播报。
2. Web 控制台点“测试 TTS”，眼镜真实播报，不是电脑扬声器播报。
3. Web 控制台点“开机语音流程”，眼镜按顺序播报三句话。
4. Web 控制台点“盐在左边”，眼镜播报“盐不在当前画面里，请往左手边调料区看。”
5. 每次 TTS 调用都在 summary 里记录 `tts_sent_to_glasses=true` 或失败原因。

推荐接口设计：

```http
POST /api/v1/glasses/tts
Content-Type: application/json

{
  "device_id": "real_glasses_001",
  "text": "盐不在当前画面里，请往左手边调料区看。",
  "volume": 85,
  "force": false,
  "use_cache": true,
  "event_key": "object.salt.left"
}
```

返回：

```json
{
  "ok": true,
  "sent_to_glasses": true,
  "backend": "ai_audio",
  "event_key": "object.salt.left"
}
```

失败时不能假装成功：

```json
{
  "ok": false,
  "sent_to_glasses": false,
  "error": "ai_audio service unavailable"
}
```

## 13. 给队友 Codex 的补充 prompt

可以把下面这段直接发给队友那边的 Codex：

```text
你现在要在 AI 眼镜厨房助手真机控制台里补齐 TTS 语音链路。注意：TTS 必须播到真实眼镜硬件上，不能使用电脑本地浏览器 SpeechSynthesis，也不能只在 Web 控制台显示文案。

请基于当前仓库里的 OpenSource-Ai-Glasses SDK 接入音频能力，优先使用 SDK 的 ai_audio TTS 接口或 examples/audio_play_example：
- ai_audio_play_tts
- ai_audio_play_tts_simple
- ai_audio_play_toast
- ai_audio_play_toast_text
- 或命令行示例：./audio_play_example -t "文本" -v 85 -F

新增一个后端接口：
POST /api/v1/glasses/tts
请求字段至少包含：
device_id, text, volume, force, use_cache, event_key

Web 控制台新增“眼镜语音测试”区域，至少包含这些按钮：
1. 开机语音流程
2. 网络连接正常
3. 厨房智能体已连接
4. 开始做菜演示
5. 盐在左边
6. 可能糊锅
7. Demo 完成

每个按钮必须真实调用眼镜端 TTS，并在控制台显示：
- text
- volume
- force
- sent_to_glasses
- backend
- error
- timestamp

推荐内置语音文案：
boot.ready: 深圳北理莫斯科大学 AI 眼镜厨房助手已启动。
network.ok: 网络连接正常，正在连接厨房智能体服务。
agent.ready: 厨房智能体已连接，可以开始做菜演示。
demo.start: 已进入厨房做菜模式。请把锅具保持在视野中央。
kitchen.scan: 正在记住厨房里的调料和工具位置。
object.salt.left: 盐不在当前画面里，请往左手边调料区看。
object.salt.found: 已找到盐，现在加入约半勺。
safety.burn_risk: 可能加热过久，请马上翻炒或关小火。
step.uncertain: 我不确定当前步骤，请把锅看清楚一点。
demo.done: 本次厨房助手演示完成。

验收标准：
1. 在真实眼镜上能听到“深圳北理莫斯科大学 AI 眼镜厨房助手已启动”。
2. Web 控制台点按钮后，声音从眼镜出来，不是电脑本地出来。
3. 如果 ai_audio / audio_play_example / socket 不可用，接口必须返回失败原因，不能假装成功。
4. summary 里必须记录 tts_sent_to_glasses=true/false。
5. 不要保留默认 SDK 示例文案，比如“你好，欢迎使用AI语音助手”。
```

## 14. 比赛现场表达建议

可以这样说：

```text
我们没有把眼镜当作普通摄像头使用，而是把它接成一个第一视角厨房智能体。眼镜端负责拍摄、显示和语音反馈，控制台负责调试状态和记录证据。现在听到的开机语音、步骤提示、调料方向提示和安全提醒，都是我们针对厨房场景重新设计并接入的语音流程。
```

不要这样说：

```text
这副眼镜所有底层系统都是我们自己写的。
```

如果老师追问硬件来源，建议诚实回答：

```text
硬件和基础 SDK 来自开源 AI 眼镜项目，我们在它的相机、显示、音频和事件接口之上，做了厨房场景智能体、Web 控制台、步骤识别流程和眼镜端语音/HUD反馈。
```

这个说法更稳，也更符合比赛里“基于平台做应用创新”的常见口径。

