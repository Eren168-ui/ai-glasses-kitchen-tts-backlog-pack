const logBox = document.getElementById("ttsLog");
const lastResult = document.getElementById("lastResult");

function appendLog(title, payload) {
  const line = [
    `# ${new Date().toLocaleTimeString()} ${title}`,
    JSON.stringify(payload, null, 2),
  ].join("\n");
  logBox.textContent = logBox.textContent === "尚未调用。" ? line : `${line}\n\n${logBox.textContent}`;
}

function renderResult(result) {
  const rows = {
    "ok": result.ok,
    "sent_to_glasses": result.sent_to_glasses,
    "event_key": result.event_key,
    "text": result.text,
    "volume": result.volume,
    "force": result.force,
    "backend": result.backend,
    "error": result.error || "--",
    "timestamp": result.timestamp,
    "command": result.command || "--",
  };
  lastResult.innerHTML = Object.entries(rows)
    .map(([key, value]) => `<dt>${key}</dt><dd class="${key === "sent_to_glasses" && value ? "ok" : ""}">${value ?? "--"}</dd>`)
    .join("");
}

async function postJson(path, body = {}) {
  const response = await fetch(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const data = await response.json();
  if (!response.ok && !data.error) data.error = `HTTP ${response.status}`;
  return data;
}

async function playPreset(eventKey) {
  const result = await postJson("/api/v1/glasses/tts", {
    device_id: "real_glasses_001",
    event_key: eventKey,
  });
  renderResult(result);
  appendLog(eventKey, result);
}

async function runGuidance(rawPayload) {
  const payload = JSON.parse(rawPayload);
  const guidanceResult = await postJson("/api/v1/kitchen/object_guidance", payload);
  appendLog("object_guidance", guidanceResult);
  const eventKey = guidanceResult.guidance?.tts_event_key;
  if (eventKey && eventKey !== "custom") {
    await playPreset(eventKey);
    return;
  }
  const customTts = await postJson("/api/v1/glasses/tts", {
    event_key: "custom",
    text: guidanceResult.guidance?.tts_text || "当前目标不在视野内，请调整视角。",
    volume: 85,
    force: false,
    use_cache: true,
  });
  renderResult(customTts);
  appendLog("custom_guidance_tts", customTts);
}

document.querySelectorAll("[data-tts-key]").forEach((button) => {
  button.addEventListener("click", () => playPreset(button.dataset.ttsKey));
});

document.querySelectorAll("[data-guidance]").forEach((button) => {
  button.addEventListener("click", () => runGuidance(button.dataset.guidance));
});

document.getElementById("bootSequence").addEventListener("click", async () => {
  const result = await postJson("/api/v1/glasses/tts/boot_sequence");
  const last = (result.results || []).slice(-1)[0] || result;
  renderResult(last);
  appendLog("boot_sequence", result);
});
