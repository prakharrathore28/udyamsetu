const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const impact = require("../udyam-times.js");
const read = name => JSON.parse(fs.readFileSync(path.join(__dirname,"../assets",name),"utf8").replace(/^\uFEFF/,""));
const data = read("udyam-times-impact.json");
const news = read("udyam-times.json");
const record = data.analyses[0];
const article = news.articles.find(a => a.id === record.article_id);

test("reviewed analysis is bound to the matching official release", () => {
  assert.ok(article);
  const result = impact.analysisFor(record,article);
  assert.ok(result);
  assert.equal(result.facts.policy_status,"not_assessed");
  assert.equal(result.publication_date,"2026-12-14");
  assert.equal(impact.analysisFor(record,{...article,source_id:"other"}),null);
  assert.equal(impact.analysisFor(record,{...article,source_url:"https://www.pib.gov.in/PressReleasePage.aspx?PRID=123"}),null);
});

test("missing source evidence or review cannot produce analysis", () => {
  assert.equal(impact.analysisFor({...record,review_status:"pending"},article),null);
  assert.equal(impact.analysisFor({...record,publication_date:"2026-02-31"},article),null);
  assert.equal(impact.analysisFor({...record,facts:{}},article),null);
  assert.equal(impact.analysisFor(undefined,article),null);
  assert.equal(impact.analysisFor({...record,source_url:"https://www.pib.gov.in.evil.test/PressReleasePage.aspx?PRID=2349471"},article),null);
});

test("policy status and links fail closed", () => {
  const result = impact.analysisFor({...record,facts:{...record.facts,policy_status:"guaranteed",application_url:"javascript:alert(1)"}},article);
  assert.equal(result.facts.policy_status,"not_assessed");
  assert.equal(result.facts.application_url,"");
  assert.equal(impact.governmentUrl("https://example.org/"),"");
  assert.equal(impact.governmentUrl("https://user:pass@services.gov.in/"),"");
  assert.equal(impact.governmentUrl("https://services.gov.in/"),"https://services.gov.in/");
});

test("labels describe policy states and actions", () => {
  assert.ok(impact.keys.every(key => typeof impact.label(key) === "string" && impact.label(key).length));
  assert.equal(impact.label("not_assessed"),"Not assessed");
  assert.equal(impact.label("approved"),"Approved");
  assert.equal(impact.label("exploreSchemes"),"Explore government schemes");
  assert.equal(impact.label("investment"),"Calculate startup investment");
});

test("references require matching catalog slugs and valid business UUIDs", () => {
  const id = "12345678-1234-1234-1234-123456789abc";
  assert.deepEqual(impact.resolveBusinesses([{id:"bad",slug:"mushroom-farming",name:"Invalid"},{id,slug:"mushroom-farming",name:"Catalog name"},{id,slug:"other",name:"Other"}],["mushroom-farming"]),
    [{id,slug:"mushroom-farming",name:"Catalog name"}]);
  assert.deepEqual(impact.resolveSchemes(null,["pmfme"]),[]);
  assert.deepEqual(impact.resolveSchemes([{slug:"other",name:"Other"}],["pmfme"]),[]);
});

test("the panel uses text nodes and makes no generation or write requests", () => {
  const js = fs.readFileSync(path.join(__dirname,"../udyam-times.js"),"utf8").split('if (typeof document !== "undefined") {')[0];
  assert.doesNotMatch(js,/\.innerHTML\s*=|UdyamAPI\.(post|put|delete)|assistant\/chat/);
  assert.match(js,/textContent/);
  assert.match(js,/businesses\?limit=100&offset=0/);
});
