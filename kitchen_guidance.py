from __future__ import annotations

from typing import Any


OBJECT_LABELS = {
    "salt": "盐",
    "soy_sauce": "生抽",
    "spatula": "锅铲",
    "plate": "盘子",
    "pan": "锅",
    "tomato": "番茄",
    "egg": "鸡蛋",
}


def default_kitchen_map() -> dict[str, dict[str, Any]]:
    return {
        "salt": {
            "label": "盐",
            "area": "左手边调料区",
            "direction": "left",
            "visual_hint": "白色小罐",
        },
        "soy_sauce": {
            "label": "生抽",
            "area": "右手边第二个深色瓶子",
            "direction": "right",
            "visual_hint": "深色瓶",
        },
        "spatula": {
            "label": "锅铲",
            "area": "锅右侧",
            "direction": "right",
            "visual_hint": "长柄工具",
        },
        "plate": {
            "label": "盘子",
            "area": "正前方架子",
            "direction": "front",
            "visual_hint": "白色圆盘",
        },
    }


def normalize_object_name(name: str) -> str:
    normalized = str(name).strip().lower()
    chinese_to_key = {value: key for key, value in OBJECT_LABELS.items()}
    return chinese_to_key.get(normalized, normalized)


def guide_required_object(
    required_object: str,
    current_objects: list[str],
    kitchen_map: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    target = normalize_object_name(required_object)
    visible = {normalize_object_name(item) for item in current_objects}
    mapping = kitchen_map or default_kitchen_map()
    info = mapping.get(target, {})
    label = info.get("label") or OBJECT_LABELS.get(target, target)

    if target in visible:
        return {
            "required_object": target,
            "label": label,
            "in_view": True,
            "direction": "current_view",
            "area": "当前视野",
            "hud_text": f"已找到{label}",
            "tts_text": f"已找到{label}，现在可以继续当前步骤。",
            "tts_event_key": "object.salt.found" if target == "salt" else "custom",
        }

    direction = info.get("direction", "unknown")
    area = info.get("area", "厨房台面附近")
    if target == "salt" and direction == "left":
        hud_text = "盐在左边"
        tts_text = "盐不在当前画面里，请往左手边调料区看。"
        tts_event_key = "object.salt.left"
    else:
        hud_text = f"{label}不在视野内"
        tts_text = f"{label}不在当前画面里，请看向{area}。"
        tts_event_key = "custom"

    return {
        "required_object": target,
        "label": label,
        "in_view": False,
        "direction": direction,
        "area": area,
        "hud_text": hud_text,
        "tts_text": tts_text,
        "tts_event_key": tts_event_key,
    }
