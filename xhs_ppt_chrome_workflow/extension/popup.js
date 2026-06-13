const API_BASE = "http://127.0.0.1:8765";
let lastResult = null;

const $ = (id) => document.getElementById(id);

async function checkHealth() {
  try {
    const res = await fetch(`${API_BASE}/health`);
    const data = await res.json();
    $("status").textContent = data.ok ? "后端已连接" : "后端异常";
  } catch {
    $("status").textContent = "后端未启动";
  }
}

async function generate() {
  $("generate").textContent = "生成中...";
  $("generate").disabled = true;
  try {
    const res = await fetch(`${API_BASE}/workflow/generate`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        topic: $("topic").value.trim() || "PPT封面改造",
        audience: $("audience").value.trim() || "职场新人",
        post_format: $("format").value,
      }),
    });
    if (!res.ok) throw new Error(await res.text());
    lastResult = await res.json();
    renderResult(lastResult);
  } catch (error) {
    alert(`生成失败：${error.message}`);
  } finally {
    $("generate").textContent = "一键生成文案和配图";
    $("generate").disabled = false;
  }
}

function renderResult(result) {
  $("result").hidden = false;
  $("title").textContent = result.title;
  $("caption").value = result.caption;
  $("images").innerHTML = "";
  for (const url of result.image_urls) {
    const img = document.createElement("img");
    img.src = `${API_BASE}${url}`;
    $("images").appendChild(img);
  }
}

async function copyText(value) {
  await navigator.clipboard.writeText(value || "");
}

async function openCreator() {
  await chrome.tabs.create({ url: "https://creator.xiaohongshu.com/publish/publish" });
}

$("generate").addEventListener("click", generate);
$("openCreator").addEventListener("click", openCreator);
$("copyTitle").addEventListener("click", () => copyText(lastResult?.title));
$("copyCaption").addEventListener("click", () => copyText(lastResult?.caption));

checkHealth();
