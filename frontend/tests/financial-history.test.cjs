const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

const source = readFileSync(path.join(__dirname, "..", "financial-history.js"), "utf8");

class Element {
  constructor() {
    this.children = [];
    this.className = "";
    this.textContent = "";
    this.disabled = false;
    this.hidden = false;
    this.listeners = {};
    this.attributes = {};
    this.classList = {
      add: name => { this.className = `${this.className} ${name}`.trim(); },
      remove: name => { this.className = this.className.split(/\s+/).filter(item => item !== name).join(" "); },
    };
  }
  append(...items) { this.children.push(...items); }
  replaceChildren(...items) { this.children = [...items]; }
  addEventListener(type, handler) { this.listeners[type] = handler; }
  setAttribute(name, value) { this.attributes[name] = value; }
  click() { return this.listeners.click?.(); }
}

function harness(api, confirm = () => true) {
  const nodes = new Map();
  const document = {
    getElementById(id) {
      if (!nodes.has(id)) nodes.set(id, new Element());
      return nodes.get(id);
    },
    createElement() { return new Element(); },
  };
  const context = { document, UdyamAPI: api, confirm, Date, Intl, JSON, String, Number, Array, window: null };
  context.window = context;
  context.globalThis = context;
  vm.runInNewContext(source, context);
  return { context, nodes };
}

test("history list uses the authenticated API and renders actual rows as text", async () => {
  const calls = [];
  const { context, nodes } = harness({
    get: async path => {
      calls.push(path);
      return { success: true, data: { total: 1, items: [{
        id: "record-1", record_type: "investment", created_at: "2026-01-01T00:00:00Z",
        inputs: { equipment_cost: 100 }, results: { total_estimated_investment: 100 },
      }] } };
    },
    delete: async () => ({ success: true }),
  });

  await context.loadFinancialHistory();
  assert.deepEqual(calls, ["financial-history?limit=20&offset=0"]);
  assert.match(nodes.get("financialHistoryStatus").textContent, /1 saved calculation/);
  const card = nodes.get("financialHistoryList").children[0];
  assert.equal(card.children[0].children[0].textContent, "Startup investment");
  assert.equal(card.children[1].children[0].textContent, "View details");
});

test("history details request the selected ID and display returned values safely", async () => {
  const calls = [];
  const { context, nodes } = harness({
    get: async path => {
      calls.push(path);
      if (path === "financial-history?limit=20&offset=0") return { success: true, data: { total: 1, items: [{
        id: "record-7", record_type: "profit", created_at: "2026-01-01T00:00:00Z",
      }] } };
      return { success: true, data: {
        id: "record-7", record_type: "profit", created_at: "2026-01-01T00:00:00Z",
        inputs: { monthly_revenue: 5000 },
        results: { note: "<img src=x onerror=alert(1)>" },
      } };
    },
    delete: async () => ({ success: true }),
  });

  await context.loadFinancialHistory();
  nodes.get("financialHistoryList").children[0].children[1].children[0].click();
  await new Promise(resolve => setTimeout(resolve, 0));
  assert.deepEqual(calls, ["financial-history?limit=20&offset=0", "financial-history/record-7"]);
  const detail = nodes.get("financialHistoryDetail");
  const allText = JSON.stringify(detail, (key, value) => key === "listeners" ? undefined : value);
  assert.match(allText, /<img src=x onerror=alert\(1\)>/);
  assert.equal(detail.className.includes("hidden"), false);
});

test("delete requires confirmation, uses the selected record ID, then refreshes", async () => {
  const calls = [];
  let listingCount = 0;
  const { context, nodes } = harness({
    get: async path => {
      calls.push(`GET ${path}`);
      listingCount += 1;
      return { success: true, data: { total: listingCount === 1 ? 1 : 0, items: listingCount === 1 ? [{
        id: "owned-record", record_type: "emi", created_at: "2026-01-01T00:00:00Z",
      }] : [] } };
    },
    delete: async path => { calls.push(`DELETE ${path}`); return { success: true }; },
  });

  await context.loadFinancialHistory();
  nodes.get("financialHistoryList").children[0].children[1].children[1].click();
  await new Promise(resolve => setTimeout(resolve, 0));
  assert.deepEqual(calls, [
    "GET financial-history?limit=20&offset=0",
    "DELETE financial-history/owned-record",
    "GET financial-history?limit=20&offset=0",
  ]);
  assert.equal(nodes.get("financialHistoryStatus").textContent, "Saved calculation deleted.");
});

