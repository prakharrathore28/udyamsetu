const test = require("node:test");
const assert = require("node:assert/strict");
const agri = require("../udyam-times-agri.js");

test("weather codes, staleness and approved links", () => {
  assert.deepEqual(agri.icon(0), ["☀", "clear"]);
  assert.deepEqual(agri.icon(95), ["⛈", "storm"]);
  assert.equal(agri.icon(1000)[1], "unknownWeather");
  assert.equal(agri.stale("2026-01-01T00:00:00Z", Date.parse("2026-01-01T07:00:00Z")), true);
  assert.equal(agri.stale("2026-01-01T00:00:00Z", Date.parse("2026-01-01T01:00:00Z")), false);
  assert.equal(agri.stale("invalid"), true);
  assert.ok(agri.safeUrl("https://open-meteo.com/en/docs"));
  for (const url of ["http://open-meteo.com", "https://open-meteo.com.evil.test", "https://user@open-meteo.com", "javascript:alert(1)"])
    assert.equal(agri.safeUrl(url), "");
});

test("all agricultural labels are available in four languages", () => {
  for (const lang of ["en", "hi", "ur", "mr"])
    for (const key of ["forecast", "location", "historical", "advisory", "fisheries", "stale", "model"])
      assert.ok(agri.label(key, lang), lang + ":" + key);
});

test("localized search retains source names and matches translated aliases", () => {
  assert.equal(agri.displayName("Wheat", "hi"), "गेहूँ");
  assert.equal(agri.displayName("Indore(F&V)", "mr"), "इंदूर(F&V)");
  assert.equal(agri.displayName("Unlisted variety", "ur"), "Unlisted variety");
  assert.equal(agri.matchesName("Wheat", "گندم"), true);
  assert.equal(agri.matchesName("Indore", "इंदौर"), true);
  assert.equal(agri.matchesName("Wheat", "Onion"), false);
});
