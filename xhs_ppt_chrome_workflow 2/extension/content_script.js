function visible(el) {
  if (!el) return false;
  const rect = el.getBoundingClientRect();
  return rect.width > 0 && rect.height > 0;
}

function setNativeValue(el, value) {
  el.focus();
  if (el.isContentEditable) {
    el.textContent = value;
  } else {
    const proto = el.tagName === "TEXTAREA" ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
    const setter = Object.getOwnPropertyDescriptor(proto, "value")?.set;
    setter ? setter.call(el, value) : (el.value = value);
  }
  el.dispatchEvent(new InputEvent("input", { bubbles: true, inputType: "insertText", data: value }));
  el.dispatchEvent(new Event("change", { bubbles: true }));
}

function findByPlaceholder(patterns) {
  const fields = [...document.querySelectorAll("input, textarea")].filter(visible);
  return fields.find((el) => {
    const text = `${el.placeholder || ""} ${el.getAttribute("aria-label") || ""}`;
    return patterns.some((pattern) => pattern.test(text));
  });
}

function findContentEditable() {
  return [...document.querySelectorAll('[contenteditable="true"]')]
    .filter(visible)
    .sort((a, b) => b.getBoundingClientRect().height - a.getBoundingClientRect().height)[0];
}

function fillPublishForm(payload) {
  const titleField = findByPlaceholder([/标题/, /title/i]) || [...document.querySelectorAll("input")].filter(visible)[0];
  const descField = findByPlaceholder([/正文/, /描述/, /内容/, /说点什么/, /desc/i]) || findContentEditable();

  if (titleField) setNativeValue(titleField, payload.title || "");
  if (descField) setNativeValue(descField, payload.caption || "");

  const imagePathText = (payload.image_paths || []).join("\n");
  navigator.clipboard?.writeText(imagePathText).catch(() => {});

  return {
    titleFilled: Boolean(titleField),
    captionFilled: Boolean(descField),
    imagePathText,
  };
}

chrome.runtime.onMessage.addListener((message, _sender, sendResponse) => {
  if (message.type !== "XHS_FILL_PUBLISH_FORM") return;
  const result = fillPublishForm(message.payload || {});
  sendResponse(result);
});
