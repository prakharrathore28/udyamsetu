const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");

const root = path.resolve(__dirname, "../..");
const html = fs.readFileSync(path.join(root, "frontend.html.html"), "utf8");
const cssPath = path.join(root, "frontend/assets/udyam.css");

test("application uses generated local CSS instead of Tailwind CDN", () => {
  assert.match(html, /href="\/assets\/udyam\.css"/);
  assert.doesNotMatch(html, /cdn\.tailwindcss\.com/);
  assert.ok(fs.existsSync(cssPath));
  const css = fs.readFileSync(cssPath, "utf8");
  assert.match(css, /\.md\\:grid-cols-2/);
  assert.match(css, /\.lang-ur/);
  assert.match(css, /\.meter-width-100/);
});

test("production page scripts are locally served and CSP dynamic actions avoid inline code", () => {
  assert.match(html, /frontend\/csp-actions\.js/);
  const plans = fs.readFileSync(path.join(root, "frontend/business-plans.js"), "utf8");
  assert.match(plans, /data-plan-action=/);
  assert.doesNotMatch(plans, /onclick="openBusinessPlan\('\$\{/);
});
