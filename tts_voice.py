from __future__ import annotations

import os
import shlex
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent
REPO_ROOT = ROOT.parents[1]
DEFAULT_AUDIO_EXAMPLE = REPO_ROOT / "SDK" / "ai_glass_sdk" / "examples" / "build" / "audio_play_example"

VOICE_PRESETS: dict[str, dict[str, Any]] = {
    "boot.ready": {
        "text": "深圳北理莫斯科大学 AI 眼镜厨房助手已启动。",
        "hud": "厨房助手启动",
        "volume": 85,
        "force": True,
        "use_cache": True,
        "level": "system",
    },
    "network.ok": {
        "text": "网络连接正常，正在连接厨房智能体服务。",
        "hud": "网络正常",
        "volume": 82,
        "force": False,
        "use_cache": True,
        "level": "system",
    },
    "agent.ready": {
        "text": "厨房智能体已连接，可以开始做菜演示。",
        "hud": "智能体已连接",
        "volume": 82,
        "force": False,
        "use_cache": True,
        "level": "system",
    },
    "demo.start": {
        "text": "已进入厨房做菜模式。请把锅具保持在视野中央。",
        "hud": "做菜模式",
        "volume": 85,
        "force": True,
        "use_cache": True,
        "level": "task",
    },
    "kitchen.scan": {
        "text": "正在记住厨房里的调料和工具位置。",
        "hud": "扫描厨房",
        "volume": 82,
        "force": False,
        "use_cache": True,
        "level": "task",
    },
    "object.salt.left": {
        "text": "盐不在当前画面里，请往左手边调料区看。",
        "hud": "盐在左边",
        "volume": 85,
        "force": False,
        "use_cache": True,
        "level": "task",
    },
    "object.salt.found": {
        "text": "已找到盐，现在加入约半勺。",
        "hud": "已找到盐",
        "volume": 85,
        "force": False,
        "use_cache": True,
        "level": "task",
    },
    "safety.burn_risk": {
        "text": "可能加热过久，请马上翻炒或关小火。",
        "hud": "防止糊锅",
        "volume": 95,
        "force": True,
        "use_cache": True,
        "level": "safety",
    },
    "step.uncertain": {
        "text": "我不确定当前步骤，请把锅看清楚一点。",
        "hud": "重新识别",
        "volume": 82,
        "force": False,
        "use_cache": True,
        "level": "confirm",
    },
    "demo.done": {
        "text": "本次厨房助手演示完成。",
        "hud": "Demo 完成",
        "volume": 85,
        "force": False,
        "use_cache": True,
        "level": "system",
    },
}

BOOT_SEQUENCE_KEYS = ["boot.ready", "network.ok", "agent.ready"]


def now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def resolve_preset(event_key: str) -> dict[str, Any]:
    if event_key not in VOICE_PRESETS:
        raise KeyError(f"unknown_tts_event_key:{event_key}")
    preset = dict(VOICE_PRESETS[event_key])
    preset["event_key"] = event_key
    return preset


def boot_sequence() -> list[dict[str, Any]]:
    return [resolve_preset(key) for key in BOOT_SEQUENCE_KEYS]


def available_presets() -> list[dict[str, Any]]:
    return [resolve_preset(key) for key in VOICE_PRESETS]


def default_command_path() -> str:
    return os.environ.get("GLASSES_TTS_COMMAND", str(DEFAULT_AUDIO_EXAMPLE))


def build_audio_command(payload: dict[str, Any], command_path: str | None = None) -> list[str]:
    command = command_path or default_command_path()
    args = [
        command,
        "-t",
        str(payload["text"]),
        "-v",
        str(int(payload.get("volume", 85))),
    ]
    if bool(payload.get("force", False)):
        args.append("-F")
    if not bool(payload.get("use_cache", True)):
        args.append("--no-cache")
    return args


def play_tts(payload: dict[str, Any], command_path: str | None = None, timeout_sec: int = 20) -> dict[str, Any]:
    text = str(payload.get("text") or "").strip()
    if not text:
        return {
            "ok": False,
            "sent_to_glasses": False,
            "backend": "invalid_request",
            "error": "empty_tts_text",
            "timestamp": now_iso(),
        }

    command = command_path or default_command_path()
    command_file = Path(command)
    if not command_file.is_file():
        return {
            "ok": False,
            "sent_to_glasses": False,
            "backend": "ai_audio_unavailable",
            "event_key": payload.get("event_key", "custom"),
            "text": text,
            "volume": int(payload.get("volume", 85)),
            "force": bool(payload.get("force", False)),
            "use_cache": bool(payload.get("use_cache", True)),
            "error": f"audio_play_example_not_found:{command}",
            "command": shlex.join(build_audio_command({"text": text, **payload}, command)),
            "timestamp": now_iso(),
        }

    args = build_audio_command({"text": text, **payload}, command)
    try:
        completed = subprocess.run(
            args,
            check=False,
            capture_output=True,
            text=True,
            timeout=timeout_sec,
        )
    except OSError as exc:
        return {
            "ok": False,
            "sent_to_glasses": False,
            "backend": "ai_audio_error",
            "error": str(exc),
            "command": shlex.join(args),
            "timestamp": now_iso(),
        }
    except subprocess.TimeoutExpired:
        return {
            "ok": False,
            "sent_to_glasses": False,
            "backend": "ai_audio_timeout",
            "error": f"tts_command_timeout_after_{timeout_sec}s",
            "command": shlex.join(args),
            "timestamp": now_iso(),
        }

    ok = completed.returncode == 0
    return {
        "ok": ok,
        "sent_to_glasses": ok,
        "backend": "ai_audio",
        "event_key": payload.get("event_key", "custom"),
        "text": text,
        "volume": int(payload.get("volume", 85)),
        "force": bool(payload.get("force", False)),
        "use_cache": bool(payload.get("use_cache", True)),
        "returncode": completed.returncode,
        "stdout": completed.stdout[-2000:],
        "stderr": completed.stderr[-2000:],
        "command": shlex.join(args),
        "timestamp": now_iso(),
        "error": "" if ok else "audio_play_example_failed",
    }
