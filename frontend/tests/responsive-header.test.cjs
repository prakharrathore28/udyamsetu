const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");

const root = path.resolve(__dirname, "../..");
const html = fs.readFileSync(path.join(root, "frontend.html.html"), "utf8");
const times = fs.readFileSync(path.join(root, "frontend/udyam-times.js"), "utf8");
const source = fs.readFileSync(path.join(root, "frontend/tailwind.input.css"), "utf8");
const built = fs.readFileSync(path.join(root, "frontend/assets/udyam.css"), "utf8");

test("full desktop navigation yields to the existing drawer until the header fits", () => {
  assert.match(html, /id="mainNavigation"/);
  assert.match(html, /id="mobileMenuToggle"/);
  assert.match(html, /max-w-\[1920px\]/);
  assert.match(times, /n\.id="nav-times"/);
  assert.match(source, /@media\s*\(max-width:\s*1799px\)[\s\S]*?#mainNavigation\s*\{\s*display:\s*none\s*!important/);
  assert.match(source, /@media\s*\(max-width:\s*1799px\)[\s\S]*?#mobileMenuToggle\s*\{\s*display:\s*flex\s*!important/);
  assert.match(built, /@media\s*\(max-width:\s*1799px\)/);
  assert.match(built, /header #mainNavigation\{display:none!important\}/);
  assert.match(built, /header #mobileMenuToggle\{display:flex!important\}/);
  const drawer = html.match(/<div id="mobileNavDrawer" class="([^"]+)"/);
  assert.ok(drawer, "navigation drawer exists");
  assert.match(drawer[1], /\bhidden\b/);
  assert.doesNotMatch(drawer[1], /\blg:hidden\b/, "drawer visibility must follow the JS hidden toggle at 1024–1799px");
  assert.match(times, /m\.id="mobile-times"/);
});

test("planner still includes its itemized API inputs and calculation result cards", () => {
  for (const id of ["inpEquipmentCost", "inpSetupCost", "inpInitialInventory", "inpLicenseCost", "inpWorkingCapital", "outLoan", "outEMI", "outProfit", "outBreakEven"]) {
    assert.match(html, new RegExp(`id="${id}"`));
  }
});
