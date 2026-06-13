const API_BASE = "http://127.0.0.1:8765";
let lastResult = null;

const $ = (id) => document.getElementById(id);

async function checkHealth() {
  try {
    const res = await fetch(`${API_BASE}/health`);
    const data = await res.json();
    const spiderReady = data.spider_xhs?.enabled;
    $("status").textContent = data.ok ? (spiderReady ? "后端+发布已连接" : "后端已连接") : "后端异常";
  } catch {
    $("status").textContent = "后端未启动";
  }
}

async function loadLatest() {
  const res = await fetch(`${API_BASE}/workflow/latest`);
  if (!res.ok) throw new Error(await res.text());
  lastResult = await res.json();
  renderResult(lastResult);
  return lastResult;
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

function fillPublishFormInPage(payload) {
  function isVisible(el) {
    if (!el) return false;
    const rect = el.getBoundingClientRect();
    const style = window.getComputedStyle(el);
    return rect.width > 0 && rect.height > 0 && style.visibility !== "hidden" && style.display !== "none";
  }

  function setValue(el, value) {
    el.scrollIntoView({ block: "center", behavior: "instant" });
    el.focus();
    if (el.isContentEditable) {
      el.innerText = value;
    } else {
      const proto = el.tagName === "TEXTAREA" ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
      const setter = Object.getOwnPropertyDescriptor(proto, "value")?.set;
      setter ? setter.call(el, value) : (el.value = value);
    }
    el.dispatchEvent(new InputEvent("input", { bubbles: true, inputType: "insertText", data: value }));
    el.dispatchEvent(new Event("change", { bubbles: true }));
    el.blur();
  }

  function fieldText(el) {
    return [
      el.placeholder,
      el.getAttribute("aria-label"),
      el.getAttribute("data-placeholder"),
      el.closest("label")?.innerText,
      el.parentElement?.innerText,
    ].filter(Boolean).join(" ");
  }

  const inputs = [...document.querySelectorAll("input, textarea")].filter(isVisible);
  const editables = [...document.querySelectorAll('[contenteditable="true"], .ql-editor, [role="textbox"]')].filter(isVisible);
  const titleField =
    inputs.find((el) => /标题|title/i.test(fieldText(el))) ||
    inputs.find((el) => (el.maxLength || 0) > 0 && (el.maxLength || 999) <= 80) ||
    inputs[0];
  const descField =
    inputs.find((el) => /正文|描述|内容|说点什么|desc|description/i.test(fieldText(el))) ||
    editables.sort((a, b) => b.getBoundingClientRect().height - a.getBoundingClientRect().height)[0] ||
    inputs.find((el) => el !== titleField && el.tagName === "TEXTAREA");

  if (titleField) setValue(titleField, payload.title || "");
  if (descField) setValue(descField, payload.caption || "");

  const imagePathText = (payload.image_paths || []).join("\n");
  navigator.clipboard?.writeText(imagePathText).catch(() => {});

  const note = document.createElement("div");
  note.textContent = `已尝试填入标题/正文；图片路径已复制到剪贴板。标题: ${titleField ? "成功" : "未找到"}，正文: ${descField ? "成功" : "未找到"}`;
  note.style.cssText = [
    "position:fixed",
    "z-index:2147483647",
    "left:24px",
    "bottom:24px",
    "max-width:520px",
    "padding:14px 16px",
    "border-radius:10px",
    "background:#20232a",
    "color:white",
    "font:14px -apple-system,BlinkMacSystemFont,'PingFang SC',sans-serif",
    "box-shadow:0 8px 30px rgba(0,0,0,.25)",
  ].join(";");
  document.body.appendChild(note);
  setTimeout(() => note.remove(), 6000);

  return {
    titleFilled: Boolean(titleField),
    captionFilled: Boolean(descField),
    copiedImagePaths: imagePathText,
  };
}

async function waitForTabComplete(tabId) {
  for (let i = 0; i < 30; i += 1) {
    const tab = await chrome.tabs.get(tabId);
    if (tab.status === "complete") return;
    await new Promise((resolve) => setTimeout(resolve, 500));
  }
}

async function importToPage() {
  try {
    const result = lastResult || await loadLatest();
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    const isCreator = tab?.url?.includes("xiaohongshu.com");
    const targetTab = isCreator
      ? tab
      : await chrome.tabs.create({ url: "https://creator.xiaohongshu.com/publish/publish" });

    await navigator.clipboard.writeText(result.image_paths.join("\n"));
    if (!isCreator) await waitForTabComplete(targetTab.id);
    const [injection] = await chrome.scripting.executeScript({
      target: { tabId: targetTab.id, allFrames: true },
      func: fillPublishFormInPage,
      args: [result],
    });
    const value = injection?.result || {};
    alert(
      `导入完成。\n标题：${value.titleFilled ? "已填入" : "未找到输入框"}\n正文：${value.captionFilled ? "已填入" : "未找到输入框"}\n图片路径已复制到剪贴板，请在上传图片时选择生成目录里的 6 张图。`
    );
  } catch (error) {
    alert(`导入失败：${error.message}`);
  }
}

async function publish(dryRun) {
  try {
    const result = lastResult || await loadLatest();
    const confirmPublish = $("confirmPublish").checked;
    if (!dryRun && !confirmPublish) {
      alert("真正发布前，请先勾选确认发布。");
      return;
    }
    const statusRes = await fetch(`${API_BASE}/xhs/status`);
    const status = await statusRes.json();
    if (!dryRun && !status.enabled) {
      alert(`还不能真发布：${status.message}\n\n你需要先下载 Spider_XHS，并用 SPIDER_XHS_PATH 启动后端。`);
      return;
    }
    const res = await fetch(`${API_BASE}/xhs/publish`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        payload_path: result.payload_path,
        cookies: $("cookies").value.trim(),
        dry_run: dryRun,
        confirm_publish: confirmPublish,
      }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || JSON.stringify(data));
    alert(dryRun ? "发布数据检查通过。" : "已提交 Spider_XHS 发布请求，请查看后端日志确认结果。");
  } catch (error) {
    alert(`发布失败：${error.message}`);
  }
}

$("generate").addEventListener("click", generate);
$("openCreator").addEventListener("click", openCreator);
$("importToPage").addEventListener("click", importToPage);
$("copyTitle").addEventListener("click", () => copyText(lastResult?.title));
$("copyCaption").addEventListener("click", () => copyText(lastResult?.caption));
$("dryRunPublish").addEventListener("click", () => publish(true));
$("publishNow").addEventListener("click", () => publish(false));

checkHealth();
