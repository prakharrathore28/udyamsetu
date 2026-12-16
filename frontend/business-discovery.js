(function () {
  "use strict";

  const state = {
    categories: [],
    categoriesStatus: "idle",
    categoriesPromise: null,
    catalog: [],
    catalogStatus: "idle",
    catalogPromise: null,
    discoveryPromise: null,
    pendingCategorySlug: null,
  };
  window.udyamBusinesses = [];

  const businessImageBySlug = {
    "dairy-farming": "dairy-farming",
    "poultry-farming": "poultry-farming",
    "vegetable-cultivation": "vegetable-cultivation",
    "mushroom-farming": "mushroom-farming",
    "kirana-store": "kirana-store",
    "tea-stall": "tea-stall",
    "food-cart": "food-cart",
    "flour-mill": "flour-mill",
    "tailoring-unit": "tailoring-unit",
    "mobile-repair": "mobile-repair",
    "digital-service-centre": "digital-service-centre",
    "pickle-making": "pickle-making",
    "papad-making": "papad-making",
    "goat-farming": "goat-farming",
    beekeeping: "beekeeping",
    "fish-farming": "fish-farming",
    "small-bakery": "small-bakery",
    "welding-workshop": "welding-workshop",
    "seed-fertilizer-shop": "seed-fertilizer-shop",
    "bicycle-repair": "bicycle-repair",
    "local-delivery-transport": "local-delivery-transport",
    "handicraft-unit": "handicraft-unit",
  };
  const categoryRepresentativeSlug = {
    agriculture: "vegetable-cultivation",
    dairy: "dairy-farming",
    "food-processing": "small-bakery",
    retail: "kirana-store",
    "food-beverage": "food-cart",
    "tailoring-textiles": "tailoring-unit",
    "poultry-livestock": "poultry-farming",
    "small-manufacturing": "flour-mill",
    "repair-services": "mobile-repair",
    "digital-services": "digital-service-centre",
    handicrafts: "handicraft-unit",
    fisheries: "fish-farming",
    transport: "local-delivery-transport",
  };

  function catalogImagePath(slug) {
    return `/assets/business-catalog-images/${encodeURIComponent(slug)}.jpg`;
  }

  const categoryImageBySlug = Object.fromEntries(
    Object.entries(categoryRepresentativeSlug).map(([category, idea]) => [category, catalogImagePath(idea)]),
  );

  function escapeBusinessHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, character => ({
      "&": "&amp;",
      "<": "&lt;",
      ">": "&gt;",
      '"': "&quot;",
      "'": "&#39;",
    })[character]);
  }

  function finiteNumber(value) {
    return typeof value === "number" && Number.isFinite(value) ? value : null;
  }

  function moneyRange(minimum, maximum) {
    if (minimum === null && maximum === null) return "Not provided";
    if (minimum === null) return `Up to ${formatINR(maximum)}`;
    if (maximum === null) return `From ${formatINR(minimum)}`;
    if (minimum === maximum) return formatINR(minimum);
    return `${formatINR(minimum)} – ${formatINR(maximum)}`;
  }

  function mapBusinessIdea(record) {
    if (!record || typeof record.id !== "string" || typeof record.name !== "string") return null;
    const category = record.category && typeof record.category === "object" ? record.category : {};
    const categorySlug = typeof category.slug === "string" ? category.slug : "";
    const businessSlug = typeof record.slug === "string" ? record.slug : "";
    const displayName = businessSlug === "food-cart" ? "Food Cart" : record.name;
    const displayDescription = businessSlug === "food-cart"
      ? "A food cart selling a small, consistent menu at a permitted location with local customer demand."
      : record.description;
    const imageSlug = businessImageBySlug[businessSlug] || categoryRepresentativeSlug[categorySlug];
    const image = imageSlug ? catalogImagePath(imageSlug) : null;

    return {
      id: record.id,
      name: displayName,
      category: typeof category.name === "string" ? category.name : "Category not provided",
      categorySlug,
      difficulty: typeof record.difficulty_level === "string" ? record.difficulty_level.replace(/_/g, " ") : "Not provided",
      investmentMin: finiteNumber(record.minimum_investment),
      investmentMax: finiteNumber(record.maximum_investment),
      expensesMin: finiteNumber(record.expected_monthly_expenses_min),
      expensesMax: finiteNumber(record.expected_monthly_expenses_max),
      revenueMin: finiteNumber(record.expected_monthly_revenue_min),
      revenueMax: finiteNumber(record.expected_monthly_revenue_max),
      profitMin: finiteNumber(record.expected_monthly_profit_min),
      profitMax: finiteNumber(record.expected_monthly_profit_max),
      desc: typeof displayDescription === "string" ? displayDescription : "",
      targetCustomer: typeof record.target_customer === "string" ? record.target_customer : "",
      skills: Array.isArray(record.required_skills)
        ? record.required_skills.filter(skill => typeof skill === "string" && skill.trim())
        : [],
      image,
      imageAlt: image ? `Illustrative image for ${record.name}` : "",
      estimateNotice: typeof record.financial_estimate_notice === "string" ? record.financial_estimate_notice : "",
      estimateBasis: typeof record.financial_estimate_basis === "string" ? record.financial_estimate_basis : "Basis not provided by catalog.",
    };
  }

  function showStatus(container, message, kind, retry) {
    if (!container) return;
    const role = kind === "error" ? "alert" : "status";
    const icon = kind === "loading" ? "progress_activity animate-spin" : kind === "error" ? "cloud_off" : "inventory_2";
    container.innerHTML = `
      <div role="${role}" class="col-span-full bg-white rounded-2xl border border-slate-200 p-6 text-center">
        <span class="material-symbols-outlined text-2xl text-[#228B45] mb-2">${icon}</span>
        <p class="text-xs text-slate-600">${escapeBusinessHTML(message)}</p>
        ${retry ? '<button type="button" data-discovery-retry class="mt-3 px-3.5 py-1.5 rounded-xl bg-[#228B45] hover:bg-[#14532D] text-white text-xs font-bold">Retry</button>' : ""}
      </div>`;
    const retryButton = container.querySelector("[data-discovery-retry]");
    if (retryButton) retryButton.addEventListener("click", () => loadBusinessDiscoveryData(true));
  }

  function renderCategoryFilter() {
    const select = document.getElementById("recCatSelect");
    if (!select) return;
    const selected = state.pendingCategorySlug || select.value || "All";
    const options = ['<option value="All">All categories</option>'];

    if (state.categoriesStatus === "loading" && !state.categories.length) {
      options.push('<option value="" disabled>Loading categories…</option>');
    } else if (state.categoriesStatus === "error") {
      options.push('<option value="" disabled>Categories unavailable</option>');
    } else if (state.categoriesStatus === "empty") {
      options.push('<option value="" disabled>No categories available</option>');
    } else {
      options.push(...state.categories.map(category =>
        `<option value="${escapeBusinessHTML(category.slug)}">${escapeBusinessHTML(category.name)}</option>`));
    }

    select.innerHTML = options.join("");
    select.disabled = state.categoriesStatus === "loading";
    const selectedExists = selected === "All" || state.categories.some(category => category.slug === selected);
    select.value = selectedExists ? selected : "All";
    if (selectedExists && state.pendingCategorySlug === selected) state.pendingCategorySlug = null;
  }

  function renderCategoryTiles() {
    const grid = document.getElementById("categoryBrowseGrid");
    if (!grid) return;
    if (state.categoriesStatus === "loading") {
      showStatus(grid, "Loading business categories…", "loading", false);
      return;
    }
    if (state.categoriesStatus === "error") {
      showStatus(grid, "Business categories could not be loaded. Check the connection and retry.", "error", true);
      return;
    }
    if (!state.categories.length) {
      showStatus(grid, "No business categories are available.", "empty", false);
      return;
    }

    grid.innerHTML = state.categories.map(category => {
      const name = escapeBusinessHTML(category.name);
      const description = escapeBusinessHTML(category.description || "");
      const image = categoryImageBySlug[category.slug] || null;
      const media = image
        ? `<img src="${escapeBusinessHTML(image)}" alt="Illustrative image for ${name}" loading="lazy" decoding="async" data-catalog-image-fallback class="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300">`
        : '<div class="w-full h-full flex items-center justify-center text-[#228B45]"><span class="material-symbols-outlined text-3xl">storefront</span></div>';
      return `
        <div role="button" tabindex="0" data-category-slug="${escapeBusinessHTML(category.slug)}" class="group cursor-pointer rounded-2xl border border-slate-200 hover:border-[#228B45] overflow-hidden bg-[#F5F7F5] hover:bg-white transition-all shadow-xs">
          <div class="h-28 overflow-hidden">${media}</div>
          <div class="p-3">
            <h4 class="text-xs font-bold text-[#14532D]">${name}</h4>
            <p class="text-[10px] text-slate-500 mt-0.5">${description || "&nbsp;"}</p>
          </div>
        </div>`;
    }).join("");

    grid.querySelectorAll("[data-category-slug]").forEach(card => {
      const activate = () => filterByCategory(card.dataset.categorySlug);
      card.addEventListener("click", activate);
      card.addEventListener("keydown", event => {
        if (event.key === "Enter" || event.key === " ") {
          event.preventDefault();
          activate();
        }
      });
    });
  }

  async function loadCategories(force = false) {
    if (!force && (state.categoriesStatus === "loaded" || state.categoriesStatus === "empty")) return state.categories;
    if (!force && state.categoriesPromise) return state.categoriesPromise;
    state.categoriesStatus = "loading";
    renderCategoryFilter();
    renderCategoryTiles();
    state.categoriesPromise = UdyamAPI.get("business-categories")
      .then(envelope => {
        if (!Array.isArray(envelope?.data)) throw new Error("Invalid category response");
        state.categories = envelope.data.filter(category =>
          category && typeof category.slug === "string" && typeof category.name === "string");
        state.categoriesStatus = state.categories.length ? "loaded" : "empty";
        renderCategoryFilter();
        renderCategoryTiles();
        return state.categories;
      })
      .catch(() => {
        state.categories = [];
        state.categoriesStatus = "error";
        state.categoriesPromise = null;
        renderCategoryFilter();
        renderCategoryTiles();
        return [];
      });
    return state.categoriesPromise;
  }

  async function fetchCatalog() {
    const items = [];
    const limit = 100;
    let offset = 0;
    let total = null;
    let pageCount = 0;
    do {
      const query = new URLSearchParams({ limit: String(limit), offset: String(offset) });
      const envelope = await UdyamAPI.get(`businesses?${query.toString()}`);
      const page = envelope?.data;
      if (!page || !Array.isArray(page.items) || !Number.isFinite(Number(page.total))) {
        throw new Error("Invalid business catalog response");
      }
      items.push(...page.items.map(mapBusinessIdea).filter(Boolean));
      total = Number(page.total);
      if (!page.items.length) break;
      offset += page.items.length;
      pageCount += 1;
      if (pageCount >= 100) throw new Error("Business catalog pagination limit exceeded");
    } while (offset < total);
    return items;
  }

  async function loadCatalog(force = false) {
    if (!force && state.catalogStatus === "loaded") return state.catalog;
    if (!force && state.catalogPromise) return state.catalogPromise;
    state.catalogStatus = "loading";
    window.renderRecommendations([]);
    state.catalogPromise = fetchCatalog()
      .then(items => {
        state.catalog = items;
        window.udyamBusinesses = items;
        state.catalogStatus = "loaded";
        window.applyRecFilters();
        window.renderDashboardCards?.();
        return state.catalog;
      })
      .catch(() => {
        state.catalog = [];
        window.udyamBusinesses = [];
        state.catalogStatus = "error";
        state.catalogPromise = null;
        window.renderRecommendations([]);
        window.renderDashboardCards?.();
        return [];
      });
    return state.catalogPromise;
  }

  function loadBusinessDiscoveryData(force = false) {
    if (state.discoveryPromise) return state.discoveryPromise;
    if (!force && state.categoriesStatus === "loaded" && state.catalogStatus === "loaded") {
      window.applyRecFilters();
      return Promise.resolve();
    }
    if (force) {
      state.categoriesPromise = null;
      state.catalogPromise = null;
      state.categoriesStatus = "idle";
      state.catalogStatus = "idle";
      state.categories = [];
      state.catalog = [];
      window.udyamBusinesses = [];
    }
    state.discoveryPromise = Promise.all([loadCategories(force), loadCatalog(force)])
      .then(() => window.applyRecFilters())
      .finally(() => { state.discoveryPromise = null; });
    return state.discoveryPromise;
  }

  function renderRecommendations(items) {
    const container = document.getElementById("recCardsGrid");
    if (!container) return;
    if (state.catalogStatus === "idle" || state.catalogStatus === "loading") {
      showStatus(container, "Loading business opportunities…", "loading", false);
      return;
    }
    if (state.catalogStatus === "error") {
      showStatus(container, "The business catalog could not be loaded. Check the connection and retry.", "error", true);
      return;
    }
    if (!state.catalog.length) {
      showStatus(container, "No business opportunities are available.", "empty", false);
      return;
    }
    if (!items.length) {
      showStatus(container, "No business opportunities match these filters.", "empty", false);
      return;
    }

    container.innerHTML = items.map(business => {
      const imageBlock = business.image
        ? `<img src="${escapeBusinessHTML(business.image)}" alt="${escapeBusinessHTML(business.imageAlt)}" loading="lazy" decoding="async" data-catalog-image-fallback class="w-full h-full object-cover"/>`
        : '<div class="w-full h-full flex items-center justify-center text-[#228B45]"><span class="material-symbols-outlined text-4xl">storefront</span></div>';
      const skillTags = business.skills.length
        ? business.skills.map(skill => `<span class="text-[10px] bg-slate-100 text-slate-700 px-2 py-0.5 rounded font-medium">${escapeBusinessHTML(skill)}</span>`).join("")
        : '<span class="text-[10px] text-slate-500">Not provided</span>';
      const canPrefillPlanner = business.investmentMin !== null && business.expensesMin !== null && business.revenueMin !== null;
      return `
        <div class="bg-white rounded-2xl border border-slate-200 overflow-hidden flex flex-col justify-between shadow-xs hover:shadow-md transition-shadow">
          <div>
            <div class="h-56 sm:h-[260px] w-full overflow-hidden rounded-t-2xl bg-[#EAF5EC]">${imageBlock}</div>
            <div class="p-5 pb-0">
              <div class="flex items-center justify-between mb-3">
                <span class="text-xs font-bold px-2.5 py-0.5 rounded bg-[#EAF5EC] text-[#14532D]">${escapeBusinessHTML(business.category)}</span>
                <span class="text-[11px] font-semibold text-emerald-800 bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">${escapeBusinessHTML(business.difficulty)}</span>
              </div>
              <h3 class="text-base font-bold text-[#14532D] mb-1 leading-snug">${escapeBusinessHTML(business.name)}</h3>
              <p class="text-xs text-slate-600 line-clamp-3 mb-4 leading-relaxed">${escapeBusinessHTML(business.desc || "Description not provided")}</p>
              <div class="grid grid-cols-2 gap-2 p-3 bg-[#F5F7F5] rounded-xl text-xs mb-4">
                <div><span class="text-slate-500 block text-[10px]">Indicative Investment</span><span class="font-bold text-slate-900 text-sm">${moneyRange(business.investmentMin, business.investmentMax)}</span></div>
                <div><span class="text-slate-500 block text-[10px]">Indicative Monthly Profit</span><span class="font-bold text-[#228B45] text-sm">${moneyRange(business.profitMin, business.profitMax)}</span></div>
              </div>
              <p class="text-[10px] text-amber-900 bg-amber-50 border border-amber-100 rounded-lg p-2 mb-3">${escapeBusinessHTML(business.estimateNotice || "Indicative estimates; actual results vary and are not guaranteed.")} ${escapeBusinessHTML(business.estimateBasis)}</p>
              <p class="text-[10px] text-slate-500 mb-3">Village and district demand, population and competitor evidence: unavailable unless source records are explicitly provided.</p>
              <div class="mb-3">
                <span class="text-[10px] font-bold uppercase tracking-wider text-slate-500 block mb-1">Key Skills:</span>
                <div class="flex flex-wrap gap-1">${skillTags}</div>
              </div>
            </div>
          </div>
          <div class="px-5 py-3 border-t border-slate-100 flex items-center justify-between gap-2">
            <span class="text-xs text-slate-500">Margin: <strong class="text-[#228B45]">Not provided</strong></span>
            <button type="button" data-plan-business-id="${escapeBusinessHTML(business.id)}" ${canPrefillPlanner ? "" : "disabled"} class="px-3.5 py-1.5 rounded-xl bg-[#228B45] hover:bg-[#14532D] text-white text-xs font-bold disabled:opacity-50">Plan Finances →</button>
          </div>
        </div>`;
    }).join("");

    container.querySelectorAll("[data-plan-business-id]:not(:disabled)").forEach(button => {
      button.addEventListener("click", () => {
        const business = state.catalog.find(item => item.id === button.dataset.planBusinessId);
        if (business) window.loadIntoPlanner(business.name, business.category, business.investmentMin, business.expensesMin, business.revenueMin);
      });
    });
  }

  function applyRecFilters() {
    if (state.catalogStatus !== "loaded") {
      renderRecommendations([]);
      return;
    }
    const categorySelect = document.getElementById("recCatSelect");
    const searchInput = document.getElementById("recSearchInput");
    const sortSelect = document.getElementById("recSortSelect");
    const minInvestmentInput = document.getElementById("recMinInvestment");
    const maxInvestmentInput = document.getElementById("recMaxInvestment");
    const categorySlug = categorySelect ? categorySelect.value : "All";
    const query = (searchInput ? searchInput.value : "").trim().toLowerCase();
    const sort = sortSelect ? sortSelect.value : "profit-desc";
    const minText = minInvestmentInput ? minInvestmentInput.value.trim() : "";
    const maxText = maxInvestmentInput ? maxInvestmentInput.value.trim() : "";
    const minInvestment = minText ? Number(minText) : null;
    const maxInvestment = maxText ? Number(maxText) : null;

    if ((minInvestment !== null && (!Number.isFinite(minInvestment) || minInvestment < 0)) ||
        (maxInvestment !== null && (!Number.isFinite(maxInvestment) || maxInvestment < 0)) ||
        (minInvestment !== null && maxInvestment !== null && minInvestment > maxInvestment)) {
      const container = document.getElementById("recCardsGrid");
      showStatus(container, "Enter a valid investment range; the minimum cannot exceed the maximum.", "empty", false);
      return;
    }

    const filtered = state.catalog.filter(business => {
      const matchesCategory = categorySlug === "All" || business.categorySlug === categorySlug;
      const searchableText = [business.name, business.desc, business.targetCustomer, ...business.skills].join(" ").toLowerCase();
      const matchesMinimum = minInvestment === null ||
        (business.investmentMax !== null && business.investmentMax >= minInvestment);
      const matchesMaximum = maxInvestment === null ||
        (business.investmentMin !== null && business.investmentMin <= maxInvestment);
      return matchesCategory && (!query || searchableText.includes(query)) && matchesMinimum && matchesMaximum;
    });
    if (sort === "investment-asc") {
      filtered.sort((a, b) => (a.investmentMin ?? Infinity) - (b.investmentMin ?? Infinity) || a.name.localeCompare(b.name));
    } else {
      filtered.sort((a, b) => (b.profitMax ?? -Infinity) - (a.profitMax ?? -Infinity) || a.name.localeCompare(b.name));
    }
    renderRecommendations(filtered);
  }

  function filterByCategory(categorySlug) {
    state.pendingCategorySlug = categorySlug;
    if (typeof window.switchView === "function") window.switchView("recommendations");
    loadBusinessDiscoveryData().then(() => {
      const select = document.getElementById("recCatSelect");
      if (select && state.categories.some(category => category.slug === categorySlug)) {
        select.value = categorySlug;
        state.pendingCategorySlug = null;
      }
      applyRecFilters();
    });
  }

  window.renderRecommendations = renderRecommendations;
  window.applyRecFilters = applyRecFilters;
  window.filterByCategory = filterByCategory;
  window.loadBusinessDiscoveryData = loadBusinessDiscoveryData;
  window.getBusinessDiscoveryState = () => ({
    categoriesStatus: state.categoriesStatus,
    catalogStatus: state.catalogStatus,
    catalogCount: state.catalog.length,
  });

  renderCategoryFilter();
  renderCategoryTiles();
  renderRecommendations([]);
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", () => loadBusinessDiscoveryData(), { once: true });
  } else {
    loadBusinessDiscoveryData();
  }
})();
