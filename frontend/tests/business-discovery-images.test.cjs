const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const test = require("node:test");

const root = path.join(__dirname, "..", "..");
const script = fs.readFileSync(path.join(__dirname, "..", "business-discovery.js"), "utf8");
const html = fs.readFileSync(path.join(root, "frontend.html.html"), "utf8");
const catalog = JSON.parse(fs.readFileSync(path.join(root, "backend", "app", "data", "business_catalog.json"), "utf8"));

function createUI() {
  const nodes = new Map();
  const makeNode = () => ({
    value: "",
    disabled: false,
    innerHTML: "",
    dataset: {},
    querySelector() { return null; },
    querySelectorAll() { return []; },
  });
  const document = {
    readyState: "complete",
    getElementById(id) {
      if (!nodes.has(id)) nodes.set(id, makeNode());
      return nodes.get(id);
    },
  };
  const window = { udyamBusinesses: [], renderDashboardCards() {} };
  const requests = [];
  const categories = catalog.categories.map((category, index) => ({ id: `category-${index}`, ...category }));
  const items = catalog.ideas.map((idea, index) => {
    const category = categories.find(entry => entry.slug === idea.category);
    return {
      id: `business-${index}`,
      slug: idea.slug,
      name: idea.name,
      category: { id: category.id, slug: category.slug, name: category.name },
      description: idea.description,
      target_customer: idea.target_customer,
      required_skills: idea.required_skills,
      difficulty_level: idea.difficulty_level,
      minimum_investment: idea.investment[0],
      maximum_investment: idea.investment[1],
      expected_monthly_expenses_min: idea.expenses[0],
      expected_monthly_expenses_max: idea.expenses[1],
      expected_monthly_revenue_min: idea.revenue[0],
      expected_monthly_revenue_max: idea.revenue[1],
      expected_monthly_profit_min: idea.profit[0],
      expected_monthly_profit_max: idea.profit[1],
      financial_estimate_notice: "Indicative estimates only; results are not guaranteed.",
      financial_estimate_basis: "Seed catalog values do not record a source or estimation method.",
    };
  });
  const UdyamAPI = {
    async get(route) {
      requests.push(route);
      if (route === "business-categories") return { success: true, data: categories };
      if (route === "businesses?limit=100&offset=0") return { success: true, data: { items, total: items.length } };
      throw new Error(`Unexpected route ${route}`);
    },
  };
  vm.runInNewContext(script, { window, document, UdyamAPI, URLSearchParams, formatINR: value => `₹${value}` });
  return { window, nodes, requests, items, categories };
}

test("every catalog idea and category tile renders its own relevant local image asset", async () => {
  const { window, nodes, requests, items, categories } = createUI();
  await window.loadBusinessDiscoveryData();

  assert.deepEqual(requests, ["business-categories", "businesses?limit=100&offset=0"]);
  const cardsHTML = nodes.get("recCardsGrid").innerHTML;
  assert.match(cardsHTML, /Food Cart/);
  assert.match(cardsHTML, /Indicative Investment/);
  assert.match(cardsHTML, /Indicative Monthly Profit/);
  assert.match(cardsHTML, /do not record a source or estimation method/i);
  assert.doesNotMatch(cardsHTML, /Mobile Food Cart/);
  assert.match(cardsHTML, /A food cart selling a small, consistent menu at a permitted location with local customer demand\./);
  assert.doesNotMatch(cardsHTML, /A mobile cart selling a small, consistent menu at a permitted location with local customer demand\./);
  const catalogImagePaths = [...cardsHTML.matchAll(/src="(\/assets\/business-catalog-images\/[^\"]+\.jpg)"/g)].map(match => match[1]);
  assert.equal(catalogImagePaths.length, items.length);
  assert.equal(new Set(catalogImagePaths).size, items.length);
  for (const imagePath of catalogImagePaths) {
    const file = path.join(root, "frontend", imagePath.replace(/^\/assets\//, "assets/"));
    assert.ok(fs.existsSync(file), `Missing business image ${imagePath}`);
  }
  assert.match(cardsHTML, /data-catalog-image-fallback/);

  const categoryHTML = nodes.get("categoryBrowseGrid").innerHTML;
  const categoryImagePaths = [...categoryHTML.matchAll(/src="(\/assets\/business-catalog-images\/[^\"]+\.jpg)"/g)].map(match => match[1]);
  assert.equal(categoryImagePaths.length, categories.length);
  for (const imagePath of categoryImagePaths) {
    const file = path.join(root, "frontend", imagePath.replace(/^\/assets\//, "assets/"));
    assert.ok(fs.existsSync(file), `Missing category image ${imagePath}`);
  }
  assert.match(html, /src="\/assets\/business-catalog-images\/vegetable-cultivation\.jpg" alt="Indian woman farmer tending vegetable crops in a green field"/);
});
