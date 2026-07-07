let state = null;

async function api(path, options = {}) {
  const res = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const data = await res.json();
  if (!res.ok && !data.ok) {
    console.warn("API warning", path, data);
  }
  return data;
}

async function post(path, body = {}) {
  return api(path, { method: "POST", body: JSON.stringify(body) });
}

function text(id, value) {
  document.getElementById(id).textContent = value ?? "--";
}

function checksPayload() {
  return {
    hud_seen_by_user: document.getElementById("hudSeen").checked,
    tts_heard_by_user: document.getElementById("ttsHeard").checked,
    physical_button_used: document.getElementById("physicalButton").checked,
    image_from_real_glasses: document.getElementById("realImage").checked,
    websocket_image: document.getElementById("wsImage").checked,
    adb_used_to_advance_mainflow: !document.getElementById("noAdb").checked,
    demo_done_received_checked: document.getElementById("doneReceived").checked,
  };
}

function render(nextState) {
  state = nextState;
  text("backend", state.backend);
  text("agent", state.agent);
  text("mode", state.mode);
  text("host", state.host);
  text("port", state.port);
  text("runId", state.current_run_id || "--");
  text("currentStep", state.current_step || 0);
  text("finalStatus", state.final_status);

  const help = {
    software_check_only: "software_check_only：纯软件流程检查，没有图片和眼镜也能跑状态机。",
    replay: "replay：使用 replay_samples 或历史 run 图片回放，不是真机拍照。",
    real_agent_pending: "real_agent_pending：未来接真实眼镜，现在只等待 agent，不伪造连接。",
  };
  text("modeHelp", help[state.mode] || "");
  document.getElementById("offlineBanner").style.display = state.not_real_glasses_demo ? "block" : "none";

  const steps = document.getElementById("steps");
  steps.innerHTML = "";
  state.steps.forEach((step) => {
    const div = document.createElement("div");
    div.className = "step";
    div.innerHTML = `
      <div class="step-title"><h3>Step ${step.id}: ${step.title}</h3><span class="tag ${step.status}">${step.status}</span></div>
      <p>HUD: ${step.hud}</p>
      <p>TTS: ${step.tts}</p>
    `;
    steps.appendChild(div);
  });

  const image = state.image || {};
  text("imageSource", image.image_source);
  text("imagePath", image.path || "--");
  text("imageSize", image.size ? `${image.size} bytes` : "--");
  text("imageMtime", image.mtime || "--");
  text("realCapture", image.is_real_glasses_capture ? "是" : "否");
  text("wsBinary", image.websocket_binary_received ? "是" : "否");
  const imageBox = document.getElementById("imageBox");
  if (image.has_image && state.current_run_id) {
    imageBox.innerHTML = `<img alt="replay capture" src="/api/runs/${state.current_run_id}/image?ts=${Date.now()}" />`;
  } else {
    imageBox.textContent = "暂无图片";
  }

  document.getElementById("visionJson").textContent = JSON.stringify(state.vision, null, 2);
  text("runDir", state.run_dir || "--");
  const runFiles = document.getElementById("runFiles");
  runFiles.innerHTML = "";
  Object.entries(state.run_files || {}).forEach(([name, exists]) => {
    const li = document.createElement("li");
    li.innerHTML = `<span class="${exists ? "ok" : "bad"}">${exists ? "存在" : "缺失"}</span> ${name}`;
    runFiles.appendChild(li);
  });
  document.getElementById("summaryPreview").textContent = state.summary_preview || "尚未保存。";
  document.getElementById("logs").textContent = (state.logs || []).join("\n");
}

async function refresh() {
  const data = await api("/api/state");
  render(data.state);
  const events = await api("/api/events");
  const box = document.getElementById("events");
  box.innerHTML = "";
  (events.events || []).slice().reverse().forEach((event) => {
    const div = document.createElement("div");
    div.className = "event";
    div.innerHTML = `<b>${event.event}</b> <span>${event.timestamp}</span><br/>mode=${event.mode} step=${event.step}<br/>${event.message || ""}`;
    box.appendChild(div);
  });
}

async function runAndRefresh(promise) {
  const result = await promise;
  if (result.state) render(result.state);
  await refresh();
}

document.querySelectorAll("[data-mode]").forEach((button) => {
  button.addEventListener("click", () => runAndRefresh(post("/api/mode", { mode: button.dataset.mode })));
});
document.getElementById("startDemo").addEventListener("click", () => runAndRefresh(post("/api/start_demo")));
document.getElementById("loadImage").addEventListener("click", () => runAndRefresh(post("/api/load_replay_image")));
document.getElementById("reloadImage").addEventListener("click", () => runAndRefresh(post("/api/load_replay_image")));
document.getElementById("manualConfirm").addEventListener("click", () => runAndRefresh(post("/api/manual_confirm")));
document.querySelectorAll("[data-send-step]").forEach((button) => {
  button.addEventListener("click", () => runAndRefresh(post("/api/send_step", { step: Number(button.dataset.sendStep) })));
});
document.querySelectorAll("[data-button-step]").forEach((button) => {
  button.addEventListener("click", () => runAndRefresh(post("/api/simulate_button", { step: Number(button.dataset.buttonStep) })));
});
document.getElementById("demoDone").addEventListener("click", () => runAndRefresh(post("/api/demo_done")));
document.getElementById("saveSummary").addEventListener("click", async () => {
  const result = await post("/api/save_summary", { checks: checksPayload() });
  document.getElementById("summaryPreview").textContent = result.summary || "";
  await refresh();
});
document.getElementById("resetRun").addEventListener("click", () => runAndRefresh(post("/api/reset")));
document.getElementById("refreshLogs").addEventListener("click", refresh);

refresh();
setInterval(refresh, 4000);
