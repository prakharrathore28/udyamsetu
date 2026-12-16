const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");

const root = path.join(__dirname, "..", "..");
const html = fs.readFileSync(path.join(root, "frontend.html.html"), "utf8");

test("homepage and dashboard feature images use local photo assets", () => {
  const featureImages = [...html.matchAll(/<img\b[^>]*>/g)].map(match => match[0]);
  const remoteGoogleImages = featureImages.filter(tag => /src="https?:\/\/lh3\.googleusercontent\.com\//.test(tag));
  assert.equal(remoteGoogleImages.length, 0, "feature images must not depend on the unavailable remote source");

  for (const asset of [
    "digital-service-centre.jpg",
    "pickle-making.jpg",
    "dairy-farming.jpg",
    "handicraft-unit.jpg",
    "welding-workshop.jpg",
  ]) {
    assert.match(html, new RegExp(`/assets/business-catalog-images/${asset.replaceAll(".", "\\.")}`));
    assert.ok(fs.existsSync(path.join(root, "frontend", "assets", "business-catalog-images", asset)));
  }
});

test("image failure fallback is local, accessible, and keeps the image box", () => {
  assert.match(html, /function handleImageError\(img\)/);
  assert.match(html, /image_not_supported/);
  assert.match(html, /fallback\.setAttribute\('role', 'img'\)/);
  assert.match(html, /fallback\.setAttribute\('aria-label'/);
  assert.doesNotMatch(html, /img\.src\s*=\s*['"]https?:\/\//);
});
