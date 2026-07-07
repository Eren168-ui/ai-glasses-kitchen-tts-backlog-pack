from __future__ import annotations

from typing import Any


VIDEO_MODE = "screen_video_test"
REAL_MODE = "real_kitchen"


def detect_source_type(vision_note: str) -> str:
    note = vision_note.lower()
    if "屏幕" in vision_note or "视频" in vision_note or "screen" in note or "video" in note:
        return "screen_video"
    if "锅" in vision_note or "食材" in vision_note or "厨房" in vision_note:
        return "real_kitchen_view"
    return "unknown"


def classify_capture_context(mode: str, vision_note: str) -> dict[str, Any]:
    source_type = detect_source_type(vision_note)
    is_video_mode = mode == VIDEO_MODE

    if is_video_mode and source_type == "screen_video":
        return {
            "accepted": True,
            "mode": mode,
            "source_type": source_type,
            "user_message": "当前是视频替代真厨房测试模式。请按视频里的做菜画面判断步骤。",
            "model_instruction": video_mode_model_instruction(),
            "boundary": "这是第一视角视频测试，不等于真实厨房验收；但可以用来验证步骤识别、HUD 和 TTS 链路。",
        }

    if mode == REAL_MODE and source_type == "screen_video":
        return {
            "accepted": False,
            "mode": mode,
            "source_type": source_type,
            "user_message": "当前是真实厨房模式，但眼镜看到的是屏幕视频。请切换到视频替代真厨房测试模式，或让眼镜看真实锅具和食材。",
            "model_instruction": real_kitchen_model_instruction(),
            "boundary": "真实厨房模式必须看真实操作现场。",
        }

    return {
        "accepted": source_type != "unknown",
        "mode": mode,
        "source_type": source_type,
        "user_message": "画面可用于当前模式。" if source_type != "unknown" else "当前画面信息不足，请调整视角。",
        "model_instruction": video_mode_model_instruction() if is_video_mode else real_kitchen_model_instruction(),
        "boundary": "",
    }


def video_mode_model_instruction() -> str:
    return (
        "当前处于视频替代真厨房测试模式。眼镜看到的可能是电脑或手机屏幕中播放的第一视角做菜视频。"
        "不要因为画面是屏幕视频就拒绝识别；请按视频里的做菜画面判断步骤、食材、工具、动作、锅内状态和风险。"
        "输出时必须标记 source_type=screen_video，并说明这不是最终真实厨房验收。"
    )


def real_kitchen_model_instruction() -> str:
    return (
        "当前处于真实厨房模式。只根据眼镜看到的真实厨房、真实锅具、真实食材和用户动作判断。"
        "如果看到的是电脑或手机屏幕里的视频，请提示切换到视频替代真厨房测试模式。"
    )


def hardware_button_mapping() -> dict[str, str]:
    return {
        "single_press": "capture_frame",
        "double_press": "confirm_or_next",
        "long_press": "repeat_tts",
        "triple_press": "mark_demo_done",
        "operator_note": "不用在全屏视频时点网页按钮；网页只负责配置和看日志，做菜过程由眼镜触碰键控制。",
    }


def video_test_runbook() -> list[dict[str, str]]:
    return [
        {
            "actor": "控制台",
            "action": "导入菜谱或教程视频，生成结构化步骤。",
            "result": "控制台显示步骤表、用量、火候、风险提醒。",
        },
        {
            "actor": "控制台",
            "action": "切换到视频替代真厨房测试模式。",
            "result": "模型提示词接受 screen_video，不再要求真实食材。",
        },
        {
            "actor": "眼镜佩戴者",
            "action": "打开第一视角做菜视频并全屏，用眼镜看屏幕；按一下眼镜触碰键采集当前画面。",
            "result": "眼镜拍到视频画面，发送给后端识别当前步骤。",
        },
        {
            "actor": "眼镜",
            "action": "收到识别结果后显示 HUD，并用 TTS 播报下一步。",
            "result": "声音和文字都从眼镜端反馈。",
        },
        {
            "actor": "眼镜佩戴者",
            "action": "双击触碰键确认当前步骤，长按重复语音，三击结束 DEMO。",
            "result": "无需离开全屏视频去点网页按钮。",
        },
    ]


def hardware_event_contract() -> dict[str, Any]:
    return {
        "capture_frame": {
            "trigger": "single_press",
            "payload": {
                "mode": VIDEO_MODE,
                "source_type": "screen_video",
                "device_id": "real_glasses_001",
                "frame_source": "glasses_camera",
            },
        },
        "confirm_or_next": {"trigger": "double_press", "event_type": "BUTTON_OK"},
        "repeat_tts": {"trigger": "long_press", "event_type": "REPEAT_TTS"},
        "mark_demo_done": {"trigger": "triple_press", "event_type": "DEMO_DONE"},
    }
