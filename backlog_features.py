from __future__ import annotations

from typing import Any

import kitchen_guidance


def priority_features() -> list[dict[str, Any]]:
    return [
        {
            "id": "kitchen_map",
            "name": "厨房地图",
            "goal": "做饭前扫一圈，记住盐、生抽、锅铲和盘子在哪里。",
            "demo": "点击扫描厨房后，控制台展示每个物品的位置和方向。",
            "hardware_feedback": "眼镜 HUD/TTS 提示目标物在哪个方向。",
            "priority": "A",
        },
        {
            "id": "out_of_view_object",
            "name": "视野外调料提示",
            "goal": "当前步骤需要盐但画面里没有时，提示往左手边调料区看。",
            "demo": "当前视野只有锅、锅铲、番茄，系统输出“盐在左边”。",
            "hardware_feedback": "眼镜播报“盐不在当前画面里，请往左手边调料区看。”",
            "priority": "A",
        },
        {
            "id": "step_status",
            "name": "当前步骤判断",
            "goal": "根据眼前对象、动作和时间判断做到哪一步。",
            "demo": "展示当前步骤、置信度、识别依据和下一步。",
            "hardware_feedback": "HUD 显示当前步骤，TTS 播报下一步。",
            "priority": "A",
        },
        {
            "id": "safety_guard",
            "name": "安全与救场提醒",
            "goal": "热锅过久、可能糊锅、刀具风险时及时打断。",
            "demo": "模拟锅底发干和颜色变深，输出糊锅风险。",
            "hardware_feedback": "安全提醒强制 TTS 打断普通提示。",
            "priority": "A",
        },
        {
            "id": "pause_recovery",
            "name": "打断后恢复",
            "goal": "用户接电话或离开厨房后，回来能恢复到刚才步骤。",
            "demo": "记录离开前步骤、用时和火候，回来后给恢复提示。",
            "hardware_feedback": "眼镜提醒先确认炉火，再继续当前步骤。",
            "priority": "B",
        },
        {
            "id": "multi_dish",
            "name": "多道菜调度",
            "goal": "汤、饭、炒菜并行时，提醒用户先处理最紧急的一项。",
            "demo": "展示多任务时间线和下一步建议。",
            "hardware_feedback": "眼镜播报当前最该看的锅或菜。",
            "priority": "B",
        },
    ]


def analyze_step_status(recipe_step: str, current_objects: list[str], elapsed_seconds: int = 0) -> dict[str, Any]:
    step = str(recipe_step)
    normalized_objects = [kitchen_guidance.normalize_object_name(item) for item in current_objects]

    if "盐" in step or "调味" in step:
        guidance = kitchen_guidance.guide_required_object("salt", normalized_objects)
        if not guidance["in_view"]:
            return {
                "current_status": "需要找盐",
                "confidence": 0.82,
                "required_object": "salt",
                "evidence": ["当前画面有锅和番茄", "当前步骤需要盐", "盐不在当前视野"],
                "next_action": "先看向左手边调料区，找到盐后再加约半勺。",
                "hud_text": guidance["hud_text"],
                "tts_text": guidance["tts_text"],
                "tts_event_key": guidance["tts_event_key"],
            }
        return {
            "current_status": "可以加盐",
            "confidence": 0.9,
            "required_object": "salt",
            "evidence": ["当前步骤需要盐", "画面中已经看到盐"],
            "next_action": "加入约半勺盐，随后翻炒均匀。",
            "hud_text": "已找到盐",
            "tts_text": "已找到盐，现在加入约半勺。",
            "tts_event_key": "object.salt.found",
        }

    if "番茄" in step and "tomato" in normalized_objects:
        return {
            "current_status": "正在炒番茄",
            "confidence": 0.78,
            "required_object": "",
            "evidence": ["画面中有番茄", "锅具在视野内", f"已持续 {elapsed_seconds} 秒"],
            "next_action": "继续中小火翻炒，番茄出汁后进入调味。",
            "hud_text": "炒番茄",
            "tts_text": "继续中小火翻炒，番茄出汁后再调味。",
            "tts_event_key": "custom",
        }

    return {
        "current_status": "需要人工确认",
        "confidence": 0.45,
        "required_object": "",
        "evidence": ["当前画面信息不足"],
        "next_action": "请把锅和手部动作保持在视野中央。",
        "hud_text": "重新识别",
        "tts_text": "我不确定当前步骤，请把锅看清楚一点。",
        "tts_event_key": "step.uncertain",
    }


def safety_check(step_name: str, elapsed_seconds: int, visual_signals: list[str] | None = None) -> dict[str, Any]:
    signals = visual_signals or []
    risk_signals = {"颜色变深", "锅底发干", "长时间没翻炒", "热锅过久"}
    risky = elapsed_seconds >= 120 or bool(risk_signals.intersection(signals))

    if risky and ("炒" in step_name or "热锅" in step_name):
        return {
            "level": "safety",
            "risk": "可能糊锅",
            "hud_text": "防止糊锅",
            "tts_text": "可能加热过久，请马上翻炒或关小火。",
            "tts_event_key": "safety.burn_risk",
            "force_tts": True,
            "evidence": signals + [f"当前步骤已持续 {elapsed_seconds} 秒"],
        }

    return {
        "level": "normal",
        "risk": "",
        "hud_text": "状态正常",
        "tts_text": "当前状态正常，请继续当前步骤。",
        "tts_event_key": "custom",
        "force_tts": False,
        "evidence": signals + [f"当前步骤已持续 {elapsed_seconds} 秒"],
    }


def recover_session(previous_step: str, elapsed_seconds: int, heat_level: str) -> dict[str, Any]:
    return {
        "resume_step": previous_step,
        "elapsed_seconds": elapsed_seconds,
        "heat_level": heat_level,
        "hud_text": f"恢复：{previous_step}",
        "tts_text": f"你刚才正在{previous_step}，已经进行了 {elapsed_seconds} 秒。请先看一下锅底，再继续下一步。",
        "safety_note": "返回厨房后先确认炉火是否需要调小或关闭。",
        "next_action": "确认锅底没有发干后，继续翻炒或进入调味。",
    }


def multi_dish_schedule(tasks: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    tasks = tasks or [
        {"name": "番茄炒蛋", "status": "炒番茄中", "remaining_seconds": 25, "urgency": 90},
        {"name": "米饭", "status": "蒸煮中", "remaining_seconds": 720, "urgency": 20},
        {"name": "紫菜蛋花汤", "status": "等待下蛋", "remaining_seconds": 90, "urgency": 55},
    ]
    ordered = sorted(tasks, key=lambda item: int(item.get("urgency", 0)), reverse=True)
    top = ordered[0]
    return {
        "tasks": ordered,
        "next_focus": top["name"],
        "hud_text": f"先处理：{top['name']}",
        "tts_text": f"现在先看{top['name']}，{top['status']}。",
    }
