const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const root = path.resolve(__dirname, "../..");
const html = fs.readFileSync(path.join(root, "frontend.html.html"), "utf8");
const js = fs.readFileSync(path.join(root, "frontend/udyam-times.js"), "utf8");
const snapshot = JSON.parse(fs.readFileSync(path.join(root, "frontend/assets/udyam-times.json"), "utf8").replace(/^\uFEFF/, ""));
const registry = JSON.parse(fs.readFileSync(path.join(root, "frontend/assets/udyam-times-sources.json"), "utf8").replace(/^\uFEFF/, ""));
const market = JSON.parse(fs.readFileSync(path.join(root, "frontend/assets/udyam-times-market.json"), "utf8").replace(/^\uFEFF/, ""));

test("Udyam Times is wired into the existing standalone frontend", () => {
  assert.match(html, /frontend\/udyam-times\.js/);
  assert.match(js, /view-times/);
  assert.match(js, /nav-times/);
  assert.match(js, /mobile-times/);
});

test("newspaper uses same-origin static snapshots and has no demo headlines", () => {
  assert.match(js, /news:\["udyam-times\.json"/);
  assert.match(js, /sources:\["udyam-times-sources\.json"/);
  assert.match(js, /new URL\("\.\/frontend\/assets\/"\+file,document\.baseURI\)/);
  assert.match(js, /loadDataset/);
  assert.ok(Array.isArray(snapshot.articles));
  assert.ok(["empty", "ok", "partial", "stale", "unavailable"].includes(snapshot.status));
  assert.equal(registry.ingestion_enabled, true);
  assert.equal(registry.scheduled_ingestion_enabled, true);
  const enabled = registry.sources.filter(source => source.ingestion_enabled === true);
  assert.deepEqual(enabled.map(source => source.id), ["pib-mumbai", "pib-delhi", "pib-bhopal", "pib-national", "pib-index"]);
  assert.ok(enabled.every(source => source.permitted_metadata_fields.includes("headline")));
  assert.match(js, /ut-category-sections/);
  assert.match(js, /dateUnavailable/);
  assert.ok(registry.sources.filter(source => !source.id.startsWith("pib-") && source.id !== "rbi").every(source => source.ingestion_enabled !== true));
});

test("source registry has approval, attribution and coverage metadata", () => {
  assert.ok(registry.sources.length >= 10);
  for (const source of registry.sources) {
    for (const key of ["official_source_name", "official_url", "access_method", "reuse_permission_status", "permitted_metadata_fields", "attribution_requirements", "supported_categories", "update_frequency", "source_availability_status"]) {
      assert.ok(Object.hasOwn(source, key), `${source.id} is missing ${key}`);
    }
  }
});

test("external content is rendered as text and Urdu direction is scoped", () => {
  assert.match(js, /root\.dir=lang\(\)==="ur"\?"rtl":"ltr"/);
  assert.match(js, /ut-category-sections/);
  assert.match(js, /allowed\.includes\(u\.origin\)/);
  assert.match(js, /textContent\s*=\s*title \? title\.text/);
  assert.doesNotMatch(js, /\.innerHTML\s*=/);
  assert.doesNotMatch(js, /https?:\/\/[^"']+\.(?:rss|xml)/i);
});

test("feed availability copy distinguishes undated headlines from an empty snapshot", () => {
  assert.match(js, /sourceMode:/);
  assert.match(js, /newsStatusUndated:/);
  assert.match(js, /newsStatusAvailable:/);
  assert.match(js, /ut-empty-text/);
});

test("market intelligence uses a separate same-origin snapshot with honest unavailable market states", () => {
  assert.match(js, /market:\["udyam-times-market\.json"/);
  assert.match(js, /function renderMarket\(\)/);
  assert.match(js, /ut-market-commodity/);
  assert.match(js, /ut-market-state/);
  assert.match(js, /ut-market-district/);
  assert.match(js, /ut-msp-season/);
  assert.match(js, /ut-msp-year/);
  assert.match(js, /ut-market-last-update/);
  assert.match(js, /marketDataIsStale/);
  assert.match(js, /minimum_price/);
  assert.match(js, /observation_date/);
  assert.match(js, /fetched_at/);
  assert.match(js, /noopener noreferrer/);
  assert.equal(market.market_prices.status, "observed");
  assert.ok(market.market_prices.records.length > 0);
  assert.equal(market.weather.records.length, 6);
  assert.ok(market.weather.records.every(row => row.days.length === 7));
  assert.ok(market.dairy_livestock.records.every(row => row.kind === "historical_average"));
  assert.equal(market.msp.records.length, 23);
  assert.ok(market.msp.records.every(row => row.price_rupees_per_quintal > 0 && row.source_url.startsWith("https://www.pib.gov.in/")));
  assert.ok(registry.sources.filter(source => ["agmarknet-data-gov-in", "enam", "imd", "nddb", "dahd"].includes(source.id)).every(source => source.ingestion_enabled !== true));
});

test("market rendering remains newspaper scoped and avoids HTML injection", () => {
	assert.match(js, /E\("section","ut-market/);
  assert.match(js, /textContent/);
  assert.doesNotMatch(js, /\.innerHTML\s*=/);
  assert.match(js, /protocol===\"https:\"/);
	assert.match(js, /ut-market-table/);
});
