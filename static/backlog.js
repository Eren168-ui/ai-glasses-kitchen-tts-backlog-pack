const featureGrid = document.getElementById("featureGrid");
const resultBox = document.getElementById("resultBox");

async function requestJson(path, options = {}) {
  const res = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  return res.json();
}

function postJson(path, body) {
  return requestJson(path, {
    method: "POST",
    body: JSON.stringify(body),
  });
}

function renderResult(title, data) {
  resultBox.textContent = [`# ${title}`, JSON.stringify(data, null, 2)].join("\n");
}

async function loadFeatures() {
  const data = await requestJson("/api/v1/backlog/features");
  featureGrid.innerHTML = (data.features || [])
    .map((item) => `
      <div class="feature-card">
        <b>${item.name} <span class="tag">${item.priority}</span></b>
        <p>${item.goal}</p>
        <p>${item.hardware_feedback}</p>
      </div>
    `)
    .join("");
}

async function runDemo(name) {
  if (name === "step-salt") {
    const data = await postJson("/api/v1/backlog/step_status", {
      recipe_step: "加盐调味",
      current_objects: ["pan", "tomato", "spatula"],
      elapsed_seconds: 70,
    });
    renderResult("当前步骤：加盐调味", data);
    return;
  }

  if (name === "safety-burn") {
    const data = await postJson("/api/v1/backlog/safety_check", {
      step_name: "炒番茄",
      elapsed_seconds: 130,
      visual_signals: ["颜色变深", "锅底发干"],
    });
    renderResult("安全提醒：可能糊锅", data);
    return;
  }

  if (name === "recovery") {
    const data = await postJson("/api/v1/backlog/recovery", {
      previous_step: "炒番茄",
      elapsed_seconds: 50,
      heat_level: "中小火",
    });
    renderResult("打断后恢复", data);
    return;
  }

  if (name === "multi-dish") {
    const data = await postJson("/api/v1/backlog/multidish", {});
    renderResult("多道菜调度", data);
  }
}

document.querySelectorAll("[data-demo]").forEach((button) => {
  button.addEventListener("click", () => runDemo(button.dataset.demo));
});

loadFeatures();
