const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const test = require("node:test");

const source = fs.readFileSync(path.join(__dirname, "..", "schemes.js"), "utf8");

class Node {
  constructor() {
    this.value = "";
    this.disabled = false;
    this.innerHTML = "";
    this.textContent = "";
    this.className = "";
    this.dataset = {};
    this.listeners = {};
    this.classList = {
      values: new Set(),
      add: (...values) => values.forEach(value => this.classList.values.add(value)),
      remove: (...values) => values.forEach(value => this.classList.values.delete(value)),
      toggle: (value, force) => force ? this.classList.values.add(value) : this.classList.values.delete(value),
    };
  }
  addEventListener(name, callback) { this.listeners[name] = callback; }
  replaceChildren(...children) { this.children = children; this.textContent = ""; }
  append(...children) { this.children = [...(this.children || []), ...children]; }
}

function harness(post) {
  const nodes = new Map();
  const document = {
    readyState: "complete",
    getElementById(id) {
      if (!nodes.has(id)) nodes.set(id, new Node());
      return nodes.get(id);
    },
    querySelectorAll() { return [{ value: "woman" }]; },
    addEventListener() {},
  };
  const window = {};
  vm.runInNewContext(source, { document, window, UdyamAPI: { post }, URL, String, Array, Number });
  return { nodes, window, getNode: id => document.getElementById(id) };
}

test("scheme recommendation sends optional supported eligibility inputs and renders returned checks honestly", async () => {
  let sent;
  const ui = harness(async (route, body) => {
    sent = { route, body };
    return {
      success: true,
      data: {
        notice: "Advisory match only.",
        items: [{
          scheme: { id: "scheme-id", name: "Example Scheme", verification_status: "verified", official_source_url: "https://example.gov" },
          relevance_score: 45,
          relevance_explanation: "The category matches the published focus.",
          eligibility_status: "UNKNOWN",
          eligibility_confirmed: false,
          eligibility_notice: "An authority decides eligibility.",
          eligibility_checks: [{ field: "applicant_age", status: "UNKNOWN", explanation: "Provide applicant age to evaluate.", verified_at: "2026-11-11", source_url: "https://example.gov/rules" }],
          checks_to_confirm: ["Confirm current terms with the official authority."],
        }],
      },
    };
  });
  const values = {
    schemeBusinessCategory: "services",
    schemeState: "Test State",
    schemeEnvironment: "rural",
    schemeProjectCost: "500000",
    schemeLoanAmount: "2000000",
    schemeApplicantAge: "34",
    schemeAnnualIncome: "450000",
    schemeBusinessSector: "services",
    schemeGreenfield: "true",
  };
  for (const [id, value] of Object.entries(values)) ui.getNode(id).value = value;

  await ui.getNode("schemeRecommendationForm").listeners.submit({ preventDefault() {} });

  assert.equal(sent.route, "schemes/recommend");
  assert.deepEqual(JSON.parse(JSON.stringify(sent.body)), {
    business_category: "services", state: "Test State", environment: "rural", project_cost: 500000,
    loan_amount: 2000000, applicant_age: 34, annual_income: 450000, business_sector: "services",
    is_greenfield: true, beneficiary_profile: ["woman"],
  });
  const results = ui.getNode("schemeRecommendationResults").innerHTML;
  assert.match(results, /Example Scheme/);
  assert.match(results, /Rules-based eligibility check: UNKNOWN/);
  assert.match(results, /applicant_age/);
  assert.match(results, /checked 2026-11-11/);
  assert.match(results, /Eligibility is informational only|authority decides eligibility/i);
  assert.equal(ui.getNode("schemeRecommendButton").disabled, false);
});

test("invalid optional age is rejected before a recommendation request", async () => {
  let calls = 0;
  const ui = harness(async () => { calls += 1; });
  ui.getNode("schemeBusinessCategory").value = "services";
  ui.getNode("schemeApplicantAge").value = "34.5";
  await ui.getNode("schemeRecommendationForm").listeners.submit({ preventDefault() {} });
  assert.equal(calls, 0);
  assert.match(ui.getNode("schemeRecommendationState").textContent, /applicant age has an invalid value/i);
});
