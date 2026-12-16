const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

const assistantSource = readFileSync(path.join(__dirname, "..", "assistant.js"), "utf8");

class Element {
  constructor(tagName = "div") {
    this.tagName = tagName;
    this.children = [];
    this.dataset = {};
    this.attributes = {};
    this.className = "";
    this.disabled = false;
    this.value = "";
    this.scrollHeight = 0;
    this.scrollTop = 0;
    this._text = "";
    this.listeners = {};
  }
  set textContent(value) { this._text = String(value); this.children = []; }
  get textContent() { return this._text + this.children.map(child => child.textContent).join(""); }
  append(...children) { this.children.push(...children); }
  setAttribute(name, value) { this.attributes[name] = String(value); }
  addEventListener(name, handler) { this.listeners[name] = handler; }
  focus() { this.focused = true; }
  closest() { return this.card || null; }
  querySelector(selector) {
    if (selector === "span") return this.children.find(child => child.tagName === "span") || null;
    if (selector.includes("data-assistant-failure")) return this.children.find(child => child.dataset.assistantFailure === "true") || null;
    if (selector.includes("clearAIChat")) return this.clearButton || null;
    return null;
  }
  remove() { this.removed = true; }
  get innerHTML() { return this._html || ""; }
  set innerHTML(value) { this._html = String(value); this.children = []; this._text = ""; }
}

function harness(post) {
  const stream = new Element();
  stream.innerHTML = "static welcome and quick prompts";
  const input = new Element("input");
  const send = new Element("button");
  const label = new Element("span");
  label.textContent = "Ask";
  send.append(label);
  const status = new Element();
  const language = new Element("select");
  language.value = "en";
  const clear = new Element("button");
  const card = { querySelector: () => clear };
  stream.card = card;
  const elements = {
    aiChatStreamUdyam: stream,
    aiInputBox: input,
    aiSendButton: send,
    aiChatStatus: status,
    langSelect: language,
  };
  const views = [];
  const document = {
    getElementById: id => elements[id] || null,
    createElement: tag => new Element(tag),
  };
  const window = { switchView: view => views.push(view) };
  const UdyamAPI = { post };
  vm.runInNewContext(assistantSource, { document, window, UdyamAPI, Map, String, JSON });
  return { stream, input, send, status, language, clear, window, views };
}

async function flush() {
  await Promise.resolve();
  await new Promise(resolve => setImmediate(resolve));
  await Promise.resolve();
}

async function waitUntilIdle(ui) {
  for (let attempt = 0; attempt < 20 && ui.send.disabled; attempt += 1) await flush();
  assert.equal(ui.send.disabled, false, "assistant request should settle");
}

test("empty input is rejected without an API request", () => {
  let calls = 0;
  const ui = harness(async () => { calls += 1; });
  ui.window.submitAIChat();
  assert.equal(ui.status.textContent, "Enter a question before sending.");
  assert.equal(calls, 0);
  assert.equal(ui.stream.children.length, 0);
});

test("503 and network failures show no answer and offer retry", async () => {
  for (const failure of [
    Object.assign(new Error("provider secret detail"), { status: 503, category: "server" }),
    Object.assign(new Error("network secret detail"), { category: "network" }),
  ]) {
    let calls = 0;
    const ui = harness(async () => { calls += 1; throw failure; });
    ui.input.value = "How should I plan a business?";
    ui.window.submitAIChat();
    await waitUntilIdle(ui);
    assert.match(ui.stream.textContent, /No AI response was generated|Could not reach the backend/);
    assert.doesNotMatch(ui.stream.textContent, /provider secret detail|network secret detail/);
    assert.equal(ui.stream.textContent.includes("Verified your query"), false);
    const retryButton = ui.stream.children.find(row => row.dataset.assistantFailure === "true")
      .children[1].children.find(child => child.dataset.assistantAction === "retry");
    assert.equal(retryButton.textContent, "Retry");
    ui.stream.listeners.click({ target: { closest: () => ({ dataset: { assistantAction: "retry" } }) } });
    await waitUntilIdle(ui);
    assert.equal(calls, 2);
  }
});

test("provider categories remain clear without displaying arbitrary backend details", async () => {
  const cases = [
    [429, "AI provider rate limit reached; try again shortly", /rate limited/],
    [503, "AI provider credentials are invalid", /credentials were rejected/],
    [503, "Configured AI model is unavailable", /configured Gemini model is unavailable/],
    [503, "AI provider could not be reached", /could not be reached/],
    [503, "private provider response body", /AI service is unavailable/],
  ];
  for (const [status, message, expected] of cases) {
    const ui = harness(async () => { throw Object.assign(new Error(message), { status, category: "server" }); });
    ui.input.value = "How can I find customers?";
    ui.window.submitAIChat();
    await waitUntilIdle(ui);
    assert.match(ui.stream.textContent, expected);
    assert.doesNotMatch(ui.stream.textContent, /private provider response body/);
  }
});

test("backend and browser timeouts are reported as separate failure layers", async () => {
  const cases = [
    [Object.assign(new Error("AI provider timed out"), { status: 504 }), /backend generation time limit/],
    [Object.assign(new Error("The backend request timed out."), { category: "timeout" }), /browser timed out waiting for the backend/],
  ];
  for (const [failure, expected] of cases) {
    const ui = harness(async () => { throw failure; });
    ui.input.value = "How can I find customers?";
    ui.window.submitAIChat();
    await waitUntilIdle(ui);
    assert.match(ui.stream.textContent, expected);
    assert.match(ui.stream.textContent, /No response was generated/);
  }
});

test("401 gives a sign-in action and never renders an answer", async () => {
  const ui = harness(async () => { throw Object.assign(new Error("unauthorized"), { status: 401, category: "unauthorized" }); });
  ui.input.value = "How should I plan a business?";
  ui.window.submitAIChat();
  await waitUntilIdle(ui);
  assert.match(ui.stream.textContent, /Sign in is required/);
  assert.doesNotMatch(ui.stream.textContent, /How can I|verified your query/);
  ui.stream.listeners.click({ target: { closest: () => ({ dataset: { assistantAction: "login" } }) } });
  assert.deepEqual(ui.views, ["profile"]);
});

test("selected language is sent, duplicate submit is ignored, and only returned content renders", async () => {
  let resolveRequest;
  const calls = [];
  const ui = harness((path, payload, options) => {
    calls.push({ path, payload, options });
    return new Promise(resolve => { resolveRequest = resolve; });
  });
  ui.language.value = "mr";
  ui.input.value = "मी माझ्या व्यवसायाची योजना कशी करू?";
  ui.window.submitAIChat();
  ui.window.submitAIChat();
  assert.equal(calls.length, 1);
  assert.equal(calls[0].path, "assistant/chat");
  assert.deepEqual(JSON.parse(JSON.stringify(calls[0].payload)), {
    message: "मी माझ्या व्यवसायाची योजना कशी करू?",
    language: "mr",
  });
  assert.equal(calls[0].options.timeoutMs, 70000);
  assert.equal(ui.send.disabled, true);
  resolveRequest({ success: true, data: { answer: "एक व्यावहारिक पाऊल घ्या.", language: "mr", note: "माहितीची खात्री करा.", calculation: null } });
  await waitUntilIdle(ui);
  assert.match(ui.stream.textContent, /एक व्यावहारिक पाऊल घ्या/);
  assert.match(ui.stream.textContent, /Assistant response · Marathi/);
  assert.match(ui.stream.textContent, /माहितीची खात्री करा/);
});
