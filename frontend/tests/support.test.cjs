const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

const source = readFileSync(path.join(__dirname, "..", "support.js"), "utf8");

class Element {
  constructor() {
    this.children = [];
    this.className = "";
    this.textContent = "";
    this.value = "";
    this.disabled = false;
    this.hidden = false;
    this.listeners = {};
    this.attributes = {};
    this.classList = {
      add: name => { this.className = `${this.className} ${name}`.trim(); },
      remove: name => { this.className = this.className.split(/\s+/).filter(item => item !== name).join(" "); },
      contains: name => this.className.split(/\s+/).includes(name),
    };
  }
  append(...items) { this.children.push(...items); }
  replaceChildren(...items) { this.children = [...items]; }
  addEventListener(type, callback) { this.listeners[type] = callback; }
  setAttribute(name, value) { this.attributes[name] = value; }
  reset() { this.wasReset = true; }
  reportValidity() { return true; }
  async submit(event) { return this.listeners.submit?.(event); }
}

function harness(api) {
  const nodes = new Map();
  const documentListeners = new Map();
  const windowListeners = new Map();
  const document = {
    readyState: "complete",
    getElementById(id) { if (!nodes.has(id)) nodes.set(id, new Element()); return nodes.get(id); },
    addEventListener(name, callback) { documentListeners.set(name, callback); },
  };
  const window = {
    UdyamAPI: api,
    addEventListener(name, callback) { windowListeners.set(name, callback); },
    switchView() {},
  };
  const context = { document, window, UdyamAPI: api, URLSearchParams, Date, Promise, Error, String, Array };
  context.globalThis = context;
  vm.runInNewContext(source, context);
  const ids = ["supportTicketForm", "supportSubject", "supportCategory", "supportPriority", "supportDescription", "supportSubmit", "supportStatus", "supportListStatus", "supportTicketList", "supportTicketDetail", "supportTicketSearch", "supportTicketRefresh", "supportAdminPanel", "supportAdminTicketList", "supportAdminStatus"];
  ids.forEach(id => document.getElementById(id));
  return { context, document, window, nodes };
}

function submitEvent() { return { prevented: false, preventDefault() { this.prevented = true; } }; }

test("ticket submit sends validated fields and shows the actual reference", async () => {
  const calls = [];
  const api = {
    async post(path, body) { calls.push([path, body]); return { success: true, data: { reference_number: "UDY-2026-00001" } }; },
    async get(path) { calls.push([path]); return { success: true, data: { items: [], total: 0 } }; },
  };
  const { nodes } = harness(api);
  nodes.get("supportSubject").value = "Login issue";
  nodes.get("supportCategory").value = "account_login";
  nodes.get("supportPriority").value = "high";
  nodes.get("supportDescription").value = "I cannot sign in after the last session ended.";
  const event = submitEvent();
  await nodes.get("supportTicketForm").submit(event);
  assert.equal(event.prevented, true);
  assert.equal(JSON.stringify(calls[0]), JSON.stringify(["support/tickets", {
    subject: "Login issue", category: "account_login", priority: "high",
    description: "I cannot sign in after the last session ended.",
  }]));
  assert.match(nodes.get("supportStatus").textContent, /UDY-2026-00001/);
  assert.equal(nodes.get("supportTicketForm").wasReset, true);
});

test("duplicate submit is blocked while the first request is pending", async () => {
  let finish;
  let count = 0;
  const api = {
    post() { count += 1; return new Promise(resolve => { finish = resolve; }); },
    async get() { return { success: true, data: { items: [], total: 0 } }; },
  };
  const { nodes } = harness(api);
  nodes.get("supportSubject").value = "Login issue";
  nodes.get("supportCategory").value = "account_login";
  nodes.get("supportPriority").value = "medium";
  nodes.get("supportDescription").value = "I cannot sign in after the last session ended.";
  const first = nodes.get("supportTicketForm").submit(submitEvent());
  await nodes.get("supportTicketForm").submit(submitEvent());
  assert.equal(count, 1);
  assert.equal(nodes.get("supportSubmit").disabled, true);
  finish({ success: true, data: { reference_number: "UDY-2026-00002" } });
  await first;
  assert.equal(nodes.get("supportSubmit").disabled, false);
});

test("ticket list is retrieved from the authenticated user's endpoint", async () => {
  const calls = [];
  const { window } = harness({
    async get(path) {
      calls.push(path);
      if (path === "support/admin/tickets?limit=50&offset=0") throw { category: "forbidden" };
      return { success: true, data: { items: [], total: 0 } };
    },
    async post() { throw new Error("not expected"); },
  });
  window.switchView("support");
  await new Promise(resolve => setTimeout(resolve, 0));
  assert.ok(calls.includes("support/tickets?limit=50&offset=0"));
  assert.ok(calls.includes("support/admin/tickets?limit=50&offset=0"));
});
