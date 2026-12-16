"use strict";

// Delegated actions for catalog markup created from live API data. Keeping action
// names in data attributes avoids generating executable inline event handlers.
document.addEventListener("click", event => {
  const button = event.target.closest("[data-load-planner]");
  if (!button) return;
  if (typeof window.loadIntoPlanner !== "function") return;
  window.loadIntoPlanner(
    button.dataset.businessName || "",
    button.dataset.businessCategory || "",
    button.dataset.capex || "",
    button.dataset.opex || "",
    button.dataset.revenue || "",
  );
});

document.addEventListener("error", event => {
  const image = event.target;
  if (image instanceof HTMLImageElement && image.hasAttribute("data-catalog-image-fallback")) {
    window.handleCatalogImageError?.(image);
  }
}, true);
