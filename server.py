from __future__ import annotations

import argparse
import json
import shutil
import socket
from datetime import datetime
from pathlib import Path
from typing import Any

from flask import Flask, jsonify, request, send_file, send_from_directory

import backlog_features
import kitchen_guidance
import tts_voice
import video_demo_flow


ROOT = Path(__file__).resolve().parent
STATIC_DIR = ROOT / "static"
RUNS_DIR = ROOT / "demo_runs"
REPLAY_DIR = ROOT / "replay_samples"

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp"}
RUNS_DIR.mkdir(exist_ok=True)
REPLAY_DIR.mkdir(exist_ok=True)

app = Flask(__name__, static_folder=str(STATIC_DIR), static_url_path="")


STEPS = [
    {
        "id": 1,
        "title": "准备番茄和鸡蛋",
        "hud": "准备番茄和鸡蛋",
        "tts": "已看到番茄和鸡蛋，请先把鸡蛋打入碗中。",
        "status": "pending",
    },
    {
        "id": 2,
        "title": "搅拌蛋液",
        "hud": "搅拌蛋液",
        "tts": "请把鸡蛋搅拌均匀，准备下锅前先放在一边。",
        "status": "pending",
    },
    {
        "id": 3,
        "title": "先炒蛋再放番茄",
        "hud": "先炒蛋再放番茄",
        "tts": "先炒鸡蛋，鸡蛋成型后盛出，再加入番茄翻炒。",
        "status": "pending",
    },
]


def now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def new_run_id() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def local_ip() -> str:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.connect(("8.8.8.8", 80))
            return sock.getsockname()[0]
    except OSError:
        return "127.0.0.1"


def empty_image_state() -> dict[str, Any]:
    return {
        "has_image": False,
        "image_source": "none",
        "path": "",
        "size": 0,
        "mtime": "",
        "is_real_glasses_capture": False,
        "websocket_binary_received": False,
    }


STATE: dict[str, Any] = {
    "backend": "Online",
    "agent": "Offline",
    "mode": "software_check_only",
    "hardware_status": "offline",
    "not_real_glasses_demo": True,
    "host": "0.0.0.0",
    "port": 8790,
    "mac_lan_ip": local_ip(),
    "current_run_id": None,
    "current_step": 0,
    "final_status": "not_started",
    "steps": [dict(step) for step in STEPS],
    "image": empty_image_state(),
    "vision": {
        "vision_mode": "manual_confirm",
        "objects": [],
        "note": "当前为人工确认，不是自动视觉识别。",
        "auto_model_status": "auto_model_not_configured",
    },
    "summary_preview": "",
    "tts_last": None,
    "tts_history": [],
    "kitchen_map": kitchen_guidance.default_kitchen_map(),
    "guidance_last": None,
}

GLOBAL_EVENTS: list[dict[str, Any]] = []
RECENT_LOGS: list[str] = []


def run_dir(run_id: str | None = None) -> Path | None:
    rid = run_id or STATE.get("current_run_id")
    return RUNS_DIR / rid if rid else None


def log_line(message: str) -> None:
    line = f"{now_iso()} {message}"
    RECENT_LOGS.append(line)
    del RECENT_LOGS[:-120]
    current = run_dir()
    if current:
        current.mkdir(parents=True, exist_ok=True)
        with (current / "run.log").open("a", encoding="utf-8") as handle:
            handle.write(line + "\n")


def add_event(event: str, message: str = "", step: int | None = None, **extra: Any) -> dict[str, Any]:
    item = {
        "timestamp": now_iso(),
        "event": event,
        "mode": STATE["mode"],
        "step": step if step is not None else STATE.get("current_step", 0),
        "message": message,
    }
    item.update(extra)
    GLOBAL_EVENTS.append(item)
    del GLOBAL_EVENTS[:-300]

    current = run_dir()
    if current:
        current.mkdir(parents=True, exist_ok=True)
        with (current / "events.jsonl").open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(item, ensure_ascii=False) + "\n")
    log_line(f"{event} {message}".strip())
    return item


def reset_steps() -> None:
    STATE["steps"] = [dict(step) for step in STEPS]
    STATE["current_step"] = 0


def record_tts_result(result: dict[str, Any]) -> None:
    STATE["tts_last"] = result
    history = STATE.setdefault("tts_history", [])
    history.append(result)
    del history[:-80]
    add_event(
        "TTS_TO_GLASSES",
        f"event_key={result.get('event_key')} sent_to_glasses={result.get('sent_to_glasses')} backend={result.get('backend')}",
        tts_sent_to_glasses=result.get("sent_to_glasses", False),
        tts_backend=result.get("backend"),
        tts_error=result.get("error", ""),
        tts_text=result.get("text", ""),
        event_key=result.get("event_key", "custom"),
    )


def tts_payload_from_request(payload: dict[str, Any]) -> dict[str, Any]:
    event_key = str(payload.get("event_key") or "custom")
    if event_key != "custom":
        resolved = tts_voice.resolve_preset(event_key)
    else:
        resolved = {
            "event_key": "custom",
            "text": str(payload.get("text") or ""),
            "volume": 85,
            "force": False,
            "use_cache": True,
        }
    for key in ("text", "volume", "force", "use_cache", "device_id"):
        if key in payload:
            resolved[key] = payload[key]
    return resolved


def set_mode(mode: str) -> None:
    if mode not in {"software_check_only", "replay", "real_agent_pending"}:
        raise ValueError("unsupported_mode")
    STATE["mode"] = mode
    STATE["not_real_glasses_demo"] = True
    if mode == "real_agent_pending":
        STATE["hardware_status"] = "waiting_for_agent"
        STATE["agent"] = "Future Real Agent"
    elif mode == "replay":
        STATE["hardware_status"] = "offline"
        STATE["agent"] = "Simulated"
    else:
        STATE["hardware_status"] = "offline"
        STATE["agent"] = "Offline"
    add_event("MODE_CHANGED", f"mode={mode}")


def ensure_run() -> str:
    if STATE.get("current_run_id"):
        return str(STATE["current_run_id"])
    return start_run()


def start_run() -> str:
    run_id = new_run_id()
    target = RUNS_DIR / run_id
    target.mkdir(parents=True, exist_ok=False)
    STATE["current_run_id"] = run_id
    STATE["final_status"] = "running"
    STATE["image"] = empty_image_state()
    STATE["vision"] = {
        "vision_mode": "manual_confirm",
        "objects": [],
        "note": "当前为人工确认，不是自动视觉识别。",
        "auto_model_status": "auto_model_not_configured",
    }
    STATE["summary_preview"] = ""
    reset_steps()
    add_event("START_KITCHEN_DEMO", "厨房三步软件流程开始", step=0)
    return run_id


def first_replay_image() -> Path | None:
    for path in sorted(REPLAY_DIR.iterdir()):
        if path.is_file() and path.suffix.lower() in IMAGE_EXTS:
            return path
    for path in sorted(RUNS_DIR.glob("*/capture_step1.*"), reverse=True):
        if path.is_file() and path.suffix.lower() in IMAGE_EXTS:
            return path
    return None


def load_replay_image() -> dict[str, Any]:
    ensure_run()
    source = first_replay_image()
    if not source:
        STATE["image"] = empty_image_state()
        add_event("REPLAY_IMAGE_LOADED", "replay_samples 中没有图片，保持占位状态", step=1)
        return {"ok": False, "error": "no_replay_image", "state": public_state()}

    target = run_dir() / "capture_step1.jpg"
    shutil.copyfile(source, target)
    stat = target.stat()
    STATE["image"] = {
        "has_image": True,
        "image_source": "replay_sample",
        "path": str(target),
        "size": stat.st_size,
        "mtime": datetime.fromtimestamp(stat.st_mtime).astimezone().isoformat(timespec="seconds"),
        "is_real_glasses_capture": False,
        "websocket_binary_received": False,
    }
    add_event("REPLAY_IMAGE_LOADED", f"image_source=replay_sample path={source}", step=1)
    return {"ok": True, "state": public_state()}


def update_step_status(step_id: int, status: str) -> None:
    for step in STATE["steps"]:
        if step["id"] == step_id:
            step["status"] = status
            STATE["current_step"] = step_id
            return
    raise ValueError("invalid_step")


def read_events(run_id: str | None = None) -> list[dict[str, Any]]:
    current = run_dir(run_id)
    if not current or not (current / "events.jsonl").is_file():
        return list(GLOBAL_EVENTS)
    rows: list[dict[str, Any]] = []
    with (current / "events.jsonl").open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def run_files(run_id: str | None = None) -> dict[str, bool]:
    current = run_dir(run_id)
    if not current:
        return {"events.jsonl": False, "run.log": False, "summary.md": False, "capture_step1.jpg": False}
    return {
        "events.jsonl": (current / "events.jsonl").is_file(),
        "run.log": (current / "run.log").is_file(),
        "summary.md": (current / "summary.md").is_file(),
        "capture_step1.jpg": (current / "capture_step1.jpg").is_file(),
    }


def public_state() -> dict[str, Any]:
    data = dict(STATE)
    data["run_dir"] = str(run_dir()) if run_dir() else ""
    data["run_files"] = run_files()
    data["events_count"] = len(read_events(STATE.get("current_run_id")))
    data["logs"] = RECENT_LOGS[-80:]
    return data


def summary_text(checks: dict[str, Any] | None = None) -> str:
    checks = checks or {}
    vision = STATE["vision"]
    image = STATE["image"]
    tts_last = STATE.get("tts_last") or {}
    lines = [
        "# Web Console V0 Demo Summary",
        "",
        f"run_id={STATE.get('current_run_id')}",
        f"demo_mode={STATE['mode']}",
        f"hardware_status={STATE['hardware_status']}",
        f"not_real_glasses_demo={str(STATE['not_real_glasses_demo']).lower()}",
        f"image_source={image.get('image_source')}",
        f"is_real_glasses_capture={str(image.get('is_real_glasses_capture')).lower()}",
        f"websocket_binary_received={str(image.get('websocket_binary_received')).lower()}",
        f"vision_mode={vision.get('vision_mode')}",
        "objects=" + ",".join(vision.get("objects") or []),
        f"hud_seen_by_user={str(bool(checks.get('hud_seen_by_user'))).lower()}",
        f"tts_heard_by_user={str(bool(checks.get('tts_heard_by_user'))).lower()}",
        f"tts_sent_to_glasses={str(bool(tts_last.get('sent_to_glasses'))).lower()}",
        f"tts_backend={tts_last.get('backend', '')}",
        f"tts_error={tts_last.get('error', '')}",
        f"physical_button_used={str(bool(checks.get('physical_button_used'))).lower()}",
        f"adb_used_to_advance_mainflow={str(bool(checks.get('adb_used_to_advance_mainflow'))).lower()}",
        f"demo_done_received={str(STATE.get('final_status') == 'DEMO_DONE').lower()}",
        "final_conclusion=MANUAL_DEMO_NOT_TESTED_HARDWARE_OFFLINE",
        "",
        "## Step Status",
    ]
    for step in STATE["steps"]:
        lines.append(f"- Step {step['id']} {step['title']}: {step['status']}")
    lines += ["", "## Notes", "- 当前没有眼镜真机，只能记录硬件离线未测试结论。"]
    return "\n".join(lines) + "\n"


@app.get("/")
def index() -> Any:
    return send_from_directory(STATIC_DIR, "index.html")


@app.get("/api/health")
def health() -> Any:
    return jsonify({"ok": True, "backend": "Online", "time": now_iso()})


@app.get("/api/state")
def api_state() -> Any:
    return jsonify({"ok": True, "state": public_state()})


@app.get("/api/v1/glasses/tts/presets")
def api_tts_presets() -> Any:
    return jsonify({"ok": True, "presets": tts_voice.available_presets()})


@app.get("/api/v1/kitchen/map")
def api_kitchen_map() -> Any:
    return jsonify({"ok": True, "kitchen_map": STATE["kitchen_map"]})


@app.post("/api/v1/kitchen/object_guidance")
def api_kitchen_object_guidance() -> Any:
    ensure_run()
    payload = request.get_json(silent=True) or {}
    required_object = str(payload.get("required_object") or "salt")
    current_objects = payload.get("current_objects") or []
    if not isinstance(current_objects, list):
        return jsonify({"ok": False, "error": "current_objects_must_be_list"}), 400
    guidance = kitchen_guidance.guide_required_object(
        required_object=required_object,
        current_objects=[str(item) for item in current_objects],
        kitchen_map=STATE["kitchen_map"],
    )
    STATE["guidance_last"] = guidance
    add_event(
        "OBJECT_GUIDANCE",
        f"required_object={guidance['required_object']} in_view={guidance['in_view']} hud={guidance['hud_text']}",
        required_object=guidance["required_object"],
        in_view=guidance["in_view"],
        direction=guidance["direction"],
        hud_text=guidance["hud_text"],
        tts_event_key=guidance["tts_event_key"],
    )
    return jsonify({"ok": True, "guidance": guidance, "state": public_state()})


@app.get("/api/v1/backlog/features")
def api_backlog_features() -> Any:
    return jsonify({"ok": True, "features": backlog_features.priority_features()})


@app.post("/api/v1/video_demo/context")
def api_video_demo_context() -> Any:
    payload = request.get_json(silent=True) or {}
    result = video_demo_flow.classify_capture_context(
        mode=str(payload.get("mode") or video_demo_flow.REAL_MODE),
        vision_note=str(payload.get("vision_note") or ""),
    )
    add_event(
        "VIDEO_DEMO_CONTEXT",
        f"mode={result['mode']} source_type={result['source_type']} accepted={result['accepted']}",
        video_mode=result["mode"],
        source_type=result["source_type"],
        accepted=result["accepted"],
    )
    return jsonify({"ok": True, "result": result})


@app.get("/api/v1/video_demo/runbook")
def api_video_demo_runbook() -> Any:
    return jsonify(
        {
            "ok": True,
            "button_mapping": video_demo_flow.hardware_button_mapping(),
            "event_contract": video_demo_flow.hardware_event_contract(),
            "runbook": video_demo_flow.video_test_runbook(),
        }
    )


@app.post("/api/v1/backlog/step_status")
def api_backlog_step_status() -> Any:
    ensure_run()
    payload = request.get_json(silent=True) or {}
    result = backlog_features.analyze_step_status(
        recipe_step=str(payload.get("recipe_step") or "加盐调味"),
        current_objects=[str(item) for item in payload.get("current_objects") or []],
        elapsed_seconds=int(payload.get("elapsed_seconds") or 0),
    )
    add_event(
        "BACKLOG_STEP_STATUS",
        f"status={result['current_status']} hud={result['hud_text']}",
        current_status=result["current_status"],
        hud_text=result["hud_text"],
        tts_event_key=result["tts_event_key"],
    )
    return jsonify({"ok": True, "result": result, "state": public_state()})


@app.post("/api/v1/backlog/safety_check")
def api_backlog_safety_check() -> Any:
    ensure_run()
    payload = request.get_json(silent=True) or {}
    result = backlog_features.safety_check(
        step_name=str(payload.get("step_name") or ""),
        elapsed_seconds=int(payload.get("elapsed_seconds") or 0),
        visual_signals=[str(item) for item in payload.get("visual_signals") or []],
    )
    add_event(
        "BACKLOG_SAFETY_CHECK",
        f"level={result['level']} risk={result['risk']}",
        safety_level=result["level"],
        risk=result["risk"],
        hud_text=result["hud_text"],
        tts_event_key=result["tts_event_key"],
    )
    return jsonify({"ok": True, "result": result, "state": public_state()})


@app.post("/api/v1/backlog/recovery")
def api_backlog_recovery() -> Any:
    ensure_run()
    payload = request.get_json(silent=True) or {}
    result = backlog_features.recover_session(
        previous_step=str(payload.get("previous_step") or "炒番茄"),
        elapsed_seconds=int(payload.get("elapsed_seconds") or 0),
        heat_level=str(payload.get("heat_level") or "中小火"),
    )
    add_event("BACKLOG_RECOVERY", result["hud_text"], resume_step=result["resume_step"])
    return jsonify({"ok": True, "result": result, "state": public_state()})


@app.post("/api/v1/backlog/multidish")
def api_backlog_multidish() -> Any:
    ensure_run()
    payload = request.get_json(silent=True) or {}
    result = backlog_features.multi_dish_schedule(payload.get("tasks") or None)
    add_event("BACKLOG_MULTI_DISH", result["hud_text"], next_focus=result["next_focus"])
    return jsonify({"ok": True, "result": result, "state": public_state()})


@app.post("/api/v1/glasses/tts")
def api_glasses_tts() -> Any:
    ensure_run()
    payload = request.get_json(silent=True) or {}
    try:
        resolved = tts_payload_from_request(payload)
    except KeyError as exc:
        return jsonify({"ok": False, "sent_to_glasses": False, "error": str(exc)}), 400
    result = tts_voice.play_tts(resolved)
    record_tts_result(result)
    return jsonify(result), 200 if result.get("ok") else 503


@app.post("/api/v1/glasses/tts/boot_sequence")
def api_glasses_tts_boot_sequence() -> Any:
    ensure_run()
    results = []
    for payload in tts_voice.boot_sequence():
        result = tts_voice.play_tts(payload)
        record_tts_result(result)
        results.append(result)
        if not result.get("ok"):
            break
    ok = bool(results) and all(item.get("ok") for item in results)
    return jsonify({"ok": ok, "results": results, "state": public_state()}), 200 if ok else 503


@app.post("/api/mode")
def api_mode() -> Any:
    try:
        set_mode((request.get_json(silent=True) or {}).get("mode", "software_check_only"))
        return jsonify({"ok": True, "state": public_state()})
    except ValueError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.post("/api/start_demo")
def api_start_demo() -> Any:
    start_run()
    return jsonify({"ok": True, "state": public_state()})


@app.post("/api/load_replay_image")
def api_load_replay_image() -> Any:
    result = load_replay_image()
    code = 200 if result.get("ok") else 404
    return jsonify(result), code


@app.post("/api/manual_confirm")
def api_manual_confirm() -> Any:
    ensure_run()
    STATE["vision"] = {
        "vision_mode": "manual_confirm",
        "objects": ["番茄", "鸡蛋"],
        "note": "人工确认，不是自动识别",
        "auto_model_status": "auto_model_not_configured",
    }
    add_event("MANUAL_CONFIRM_OBJECTS", "objects=番茄,鸡蛋；人工确认，不是自动识别", step=1)
    return jsonify({"ok": True, "vision": STATE["vision"], "state": public_state()})


@app.post("/api/send_step")
def api_send_step() -> Any:
    ensure_run()
    payload = request.get_json(silent=True) or {}
    step_id = int(payload.get("step", STATE.get("current_step") or 1))
    if step_id < 1 or step_id > 3:
        return jsonify({"ok": False, "error": "invalid_step"}), 400
    update_step_status(step_id, "display_ready")
    add_event("DISPLAY_READY", f"Step {step_id} HUD ready for future agent", step=step_id)
    update_step_status(step_id, "speak_ready")
    add_event("SPEAK_READY", f"Step {step_id} TTS ready for future agent", step=step_id)
    update_step_status(step_id, "waiting_button")
    add_event("WAIT_BUTTON_SIMULATED", f"Step {step_id} waiting simulated BUTTON_OK", step=step_id)
    return jsonify({"ok": True, "state": public_state()})


@app.post("/api/simulate_button")
def api_simulate_button() -> Any:
    ensure_run()
    payload = request.get_json(silent=True) or {}
    step_id = int(payload.get("step", STATE.get("current_step") or 1))
    if step_id < 1 or step_id > 3:
        return jsonify({"ok": False, "error": "invalid_step"}), 400
    update_step_status(step_id, "button_ok")
    add_event("BUTTON_OK_SIMULATED", f"Step {step_id} BUTTON_OK simulated; not physical button", step=step_id)
    update_step_status(step_id, "done")
    return jsonify({"ok": True, "state": public_state()})


@app.post("/api/demo_done")
def api_demo_done() -> Any:
    ensure_run()
    STATE["final_status"] = "DEMO_DONE"
    add_event("DEMO_DONE", "software/replay flow completed; no hardware validation", step=STATE.get("current_step", 0))
    return jsonify({"ok": True, "state": public_state()})


@app.post("/api/save_summary")
def api_save_summary() -> Any:
    ensure_run()
    payload = request.get_json(silent=True) or {}
    text = summary_text(payload.get("checks") or {})
    current = run_dir()
    (current / "summary.md").write_text(text, encoding="utf-8")
    STATE["summary_preview"] = text
    add_event("SUMMARY_SAVED", "summary.md saved with hardware offline conclusion")
    return jsonify({"ok": True, "summary": text, "state": public_state()})


@app.post("/api/reset")
def api_reset() -> Any:
    STATE["current_run_id"] = None
    STATE["current_step"] = 0
    STATE["final_status"] = "not_started"
    STATE["image"] = empty_image_state()
    STATE["vision"] = {
        "vision_mode": "manual_confirm",
        "objects": [],
        "note": "当前为人工确认，不是自动视觉识别。",
        "auto_model_status": "auto_model_not_configured",
    }
    STATE["summary_preview"] = ""
    reset_steps()
    add_event("MODE_CHANGED", "reset_current_run")
    return jsonify({"ok": True, "state": public_state()})


@app.get("/api/events")
def api_events() -> Any:
    return jsonify({"ok": True, "events": read_events(STATE.get("current_run_id"))})


@app.get("/api/runs")
def api_runs() -> Any:
    rows = []
    for path in sorted(RUNS_DIR.iterdir(), reverse=True):
        if path.is_dir():
            rows.append({"run_id": path.name, "path": str(path), "files": run_files(path.name)})
    return jsonify({"ok": True, "runs": rows})


@app.get("/api/runs/<run_id>/summary")
def api_run_summary(run_id: str) -> Any:
    path = RUNS_DIR / run_id / "summary.md"
    if not path.is_file():
        return jsonify({"ok": False, "error": "summary_not_found"}), 404
    return jsonify({"ok": True, "run_id": run_id, "summary": path.read_text(encoding="utf-8")})


@app.get("/api/runs/<run_id>/image")
def api_run_image(run_id: str) -> Any:
    path = RUNS_DIR / run_id / "capture_step1.jpg"
    if not path.is_file():
        return jsonify({"ok": False, "error": "image_not_found"}), 404
    return send_file(path)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8790)
    args = parser.parse_args()
    STATE["host"] = args.host
    STATE["port"] = args.port
    add_event("BACKEND_STARTED", f"host={args.host} port={args.port}")
    app.run(host=args.host, port=args.port, debug=False, threaded=True)


if __name__ == "__main__":
    main()
