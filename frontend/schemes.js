(function () {
  "use strict";

  const PAGE_SIZE = 3;
  let currentOffset = 0;
  let currentItems = [];
  let totalItems = 0;
  let loadedOffset = null;
  let listRequest = null;
  let recommendationRequest = null;
  let initialized = false;

  function byId(id) { return document.getElementById(id); }

  function escapeHtml(value) {
    return String(value ?? "").replace(/[&<>"']/g, character => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
    })[character]);
  }

  function textOrFallback(value, fallback = "Not provided in the available scheme record.") {
    return typeof value === "string" && value.trim() ? value : fallback;
  }

  function errorMessage(error) {
    if (Array.isArray(error?.details)) {
      const messages = [...new Set(error.details.map(item => item?.msg).filter(Boolean))];
      if (messages.length) return messages.join(" ");
    }
    if (typeof error?.details === "string" && error.details) return error.details;
    return error?.message || "The request could not be completed.";
  }

  function listMarkup(values) {
    if (!Array.isArray(values) || values.length === 0) return `<p class="text-xs text-slate-500">Not provided in the available scheme record.</p>`;
    return `<ul class="list-disc pl-5 space-y-1 text-xs text-slate-600">${values.map(value => `<li>${escapeHtml(value)}</li>`).join("")}</ul>`;
  }

  function verification(item) {
    if (item?.verification_status === "verified") {
      return { label: "Verified", classes: "text-emerald-800 bg-emerald-50 border-emerald-200" };
    }
    if (item?.verification_status === "requires_verification") {
      return { label: "Requires verification", classes: "text-amber-900 bg-amber-50 border-amber-200" };
    }
    return { label: "Verification status unavailable", classes: "text-slate-700 bg-slate-100 border-slate-200" };
  }

  function officialLink(url, label = "Open official source ↗") {
    if (typeof url !== "string" || !url.trim()) return `<span class="text-xs text-slate-500">Official source URL unavailable</span>`;
    try {
      const parsed = new URL(url);
      if (parsed.protocol !== "https:" && parsed.protocol !== "http:") throw new Error("Unsupported URL scheme");
      return `<a href="${escapeHtml(parsed.href)}" target="_blank" rel="noopener noreferrer" class="inline-flex items-center gap-1 text-xs font-bold text-[#14532D] underline hover:text-[#228B45]">${escapeHtml(label)}</a>`;
    } catch (_) {
      return `<span class="text-xs text-slate-500">Official source URL unavailable</span>`;
    }
  }

  function showListState(message, { error = false, retry = false } = {}) {
    const state = byId("schemeListState");
    if (!state) return;
    state.replaceChildren();
    state.className = `bg-white p-5 rounded-2xl border ${error ? "border-rose-200 text-rose-800" : "border-slate-200 text-slate-600"} text-sm`;
    const copy = document.createElement("p");
    copy.textContent = message;
    state.append(copy);
    if (retry) {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "mt-3 px-4 py-2 rounded-xl bg-[#14532D] text-white text-xs font-bold";
      button.textContent = "Retry";
      button.addEventListener("click", () => { loadedOffset = null; void loadSchemes(true); });
      state.append(button);
    }
    state.classList.remove("hidden");
  }

  function cardMarkup(scheme) {
    const status = verification(scheme);
    const description = textOrFallback(scheme.description);
    const beneficiaries = textOrFallback(scheme.target_beneficiaries);
    const assistance = textOrFallback(scheme.financial_assistance);
    const lastVerified = textOrFallback(scheme.last_verified_at, "Last verification date unavailable.");
    return `
      <article class="min-w-0 break-words bg-white rounded-2xl border border-slate-200 p-6 flex flex-col justify-between shadow-xs">
        <div>
          <span class="inline-flex text-[10px] font-bold uppercase tracking-wider px-2 py-1 rounded border ${status.classes}">${status.label}</span>
          <h3 class="text-base font-bold text-[#14532D] mt-2 mb-1">${escapeHtml(textOrFallback(scheme.name, "Scheme name unavailable"))}</h3>
          <p class="text-xs text-slate-600 mb-3">${escapeHtml(description)}</p>
          <div class="p-3 bg-[#EAF5EC] rounded-xl border border-emerald-200 text-xs mb-4">
            <span class="text-[10px] font-bold text-[#14532D] block">Financial assistance</span>
            <p class="font-bold text-[#14532D] mt-0.5">${escapeHtml(assistance)}</p>
          </div>
          <div class="space-y-2 text-xs text-slate-600 mb-4">
            <p><strong>Target beneficiaries:</strong> ${escapeHtml(beneficiaries)}</p>
            <p><strong>Eligibility:</strong> ${escapeHtml(textOrFallback(scheme.eligibility_summary))}</p>
            <p><strong>Documents:</strong> ${escapeHtml(textOrFallback(scheme.document_checklist_status))}</p>
            <p><strong>Last verified:</strong> ${escapeHtml(lastVerified)}</p>
            <p class="text-slate-500">${escapeHtml(textOrFallback(scheme.status_note, "No verification note provided."))}</p>
            ${scheme.verification_warning ? `<p class="text-amber-900 bg-amber-50 border border-amber-200 rounded-lg p-2">${escapeHtml(scheme.verification_warning)}</p>` : ""}
          </div>
        </div>
        <div class="pt-3 border-t border-slate-100 flex flex-wrap items-center justify-between gap-3">
          <button type="button" data-scheme-detail="${escapeHtml(scheme.id)}" class="text-xs font-bold text-[#14532D] underline">View details</button>
          ${officialLink(scheme.official_source_url)}
        </div>
      </article>`;
  }

  function renderCurrentPage() {
    const container = byId("schemesCardsContainer");
    const search = (byId("schemeSearch")?.value || "").trim().toLocaleLowerCase();
    const statusFilter = byId("schemeVerificationFilter")?.value || "all";
    const matches = currentItems.filter(scheme => {
      const nameMatches = !search || String(scheme.name || "").toLocaleLowerCase().includes(search);
      const statusMatches = statusFilter === "all" || scheme.verification_status === statusFilter;
      return nameMatches && statusMatches;
    });
    container.innerHTML = matches.map(cardMarkup).join("");
    container.classList.toggle("hidden", matches.length === 0);

    const state = byId("schemeListState");
    const summary = byId("schemePageSummary");
    if (summary) {
      const first = totalItems === 0 ? 0 : currentOffset + 1;
      const last = Math.min(currentOffset + currentItems.length, totalItems);
      summary.textContent = `Showing ${first}–${last} of ${totalItems}; ${matches.length} match on this page`;
    }
    if (matches.length === 0) {
      showListState(currentItems.length ? "No schemes on this page match those filters. Try another page or clear the filters." : "No schemes are available.");
    } else if (state) {
      state.replaceChildren();
      state.classList.add("hidden");
    }

    const pagination = byId("schemePagination");
    const previous = byId("schemePrevious");
    const next = byId("schemeNext");
    pagination.classList.toggle("hidden", totalItems <= PAGE_SIZE);
    previous.disabled = currentOffset <= 0;
    next.disabled = currentOffset + PAGE_SIZE >= totalItems;
    byId("schemePaginationLabel").textContent = `Page ${Math.floor(currentOffset / PAGE_SIZE) + 1} of ${Math.max(1, Math.ceil(totalItems / PAGE_SIZE))}`;
  }

  async function loadSchemes(force = false) {
    if (listRequest) return listRequest;
    if (!force && loadedOffset === currentOffset) {
      renderCurrentPage();
      return;
    }
    const container = byId("schemesCardsContainer");
    container.classList.add("hidden");
    byId("schemePagination").classList.add("hidden");
    byId("schemePageSummary").textContent = "";
    showListState("Loading schemes from the backend…");
    listRequest = (async () => {
      try {
        const response = await UdyamAPI.get(`schemes?limit=${PAGE_SIZE}&offset=${currentOffset}`);
        const page = response?.data;
        if (response?.success !== true || !Array.isArray(page?.items) || !Number.isFinite(page?.total)) {
          throw new Error("The backend returned an unexpected schemes response.");
        }
        currentItems = page.items;
        totalItems = page.total;
        loadedOffset = currentOffset;
        renderCurrentPage();
      } catch (error) {
        showListState(errorMessage(error) || "Schemes could not be loaded. Check your connection and retry.", { error: true, retry: true });
        container.classList.add("hidden");
      } finally {
        listRequest = null;
      }
    })();
    return listRequest;
  }

  function renderDetail(scheme) {
    const status = verification(scheme);
    const badge = byId("schemeDetailStatus");
    badge.textContent = status.label;
    badge.className = `inline-flex text-[10px] font-bold uppercase tracking-wider px-2.5 py-1 rounded border ${status.classes}`;
    byId("schemeDetailTitle").textContent = textOrFallback(scheme.name, "Scheme details");
    const details = [
      ["Description", scheme.description],
      ["Target beneficiaries", scheme.target_beneficiaries],
      ["Eligibility summary", scheme.eligibility_summary],
      ["Financial assistance", scheme.financial_assistance],
      ["Benefits", scheme.benefits],
      ["Required documents", scheme.required_documents],
      ["Document checklist status", scheme.document_checklist_status],
      ["Application process", scheme.application_process],
      ["Verification note", scheme.status_note],
      ["Review warning", scheme.verification_warning],
      ["Last verified", scheme.last_verified_at],
    ];
    byId("schemeDetailContent").innerHTML = details.map(([label, value]) => `
      <section><h3 class="text-xs font-bold text-[#14532D] mb-1">${escapeHtml(label)}</h3>
      ${Array.isArray(value) ? listMarkup(value) : `<p class="text-xs leading-relaxed text-slate-600">${escapeHtml(textOrFallback(value))}</p>`}</section>`).join("") +
      `<section class="pt-3 border-t border-slate-100">${officialLink(scheme.official_source_url)}</section>`;
  }

  async function openSchemeDetail(schemeId) {
    const modal = byId("schemeDetailModal");
    modal.classList.remove("hidden");
    byId("schemeDetailTitle").textContent = "Loading scheme details…";
    byId("schemeDetailStatus").textContent = "";
    byId("schemeDetailContent").textContent = "Loading details from the backend…";
    try {
      const response = await UdyamAPI.get(`schemes/${encodeURIComponent(schemeId)}`);
      if (response?.success !== true || !response.data?.id) throw new Error("The backend returned an unexpected scheme detail response.");
      renderDetail(response.data);
    } catch (error) {
      byId("schemeDetailTitle").textContent = "Scheme details unavailable";
      const content = byId("schemeDetailContent");
      content.replaceChildren();
      const message = document.createElement("p");
      message.className = "text-sm text-rose-700";
      message.textContent = errorMessage(error) || "The scheme details could not be loaded.";
      const retry = document.createElement("button");
      retry.type = "button";
      retry.className = "px-4 py-2 rounded-xl bg-[#14532D] text-white text-xs font-bold";
      retry.textContent = "Retry";
      retry.addEventListener("click", () => void openSchemeDetail(schemeId));
      content.append(message, retry);
    }
  }

  function recommendationCard(item) {
    const scheme = item?.scheme || {};
    const status = verification(scheme);
    const checks = Array.isArray(item?.checks_to_confirm) ? item.checks_to_confirm : [];
    const eligibility = Array.isArray(item?.eligibility_checks) ? item.eligibility_checks : [];
    const eligibilityStatus = ["PASS", "FAIL", "UNKNOWN"].includes(item?.eligibility_status) ? item.eligibility_status : "UNKNOWN";
    const statusClasses = eligibilityStatus === "PASS" ? "text-emerald-900 bg-emerald-50 border-emerald-200" : eligibilityStatus === "FAIL" ? "text-rose-900 bg-rose-50 border-rose-200" : "text-amber-900 bg-amber-50 border-amber-200";
    const eligibilityMarkup = eligibility.length ? `<ul class="space-y-2">${eligibility.map(check => {
      const checkStatus = ["PASS", "FAIL", "UNKNOWN"].includes(check?.status) ? check.status : "UNKNOWN";
      const checkClass = checkStatus === "PASS" ? "text-emerald-800" : checkStatus === "FAIL" ? "text-rose-800" : "text-amber-900";
      const source = check?.source_url ? officialLink(check.source_url, "Source") : "";
      return `<li class="text-xs text-slate-600"><strong class="${checkClass}">${checkStatus}</strong> · ${escapeHtml(check?.field || "Condition")}: ${escapeHtml(check?.explanation || "Not enough sourced information to assess this condition.")} ${source}${check?.verified_at ? `<span class="text-[10px] text-slate-500">(checked ${escapeHtml(check.verified_at)})</span>` : ""}</li>`;
    }).join("")}</ul>` : `<p class="text-xs text-amber-900">No complete source-backed eligibility checks are available; status remains UNKNOWN.</p>`;
    return `<article class="bg-white border border-slate-200 rounded-2xl p-4 space-y-3">
      <div class="flex flex-wrap items-start justify-between gap-2"><div class="min-w-0 break-words"><h3 class="font-bold text-sm text-[#14532D]">${escapeHtml(textOrFallback(scheme.name, "Scheme name unavailable"))}</h3>
      <p class="text-[10px] text-slate-500 mt-1">Relevance score: ${escapeHtml(item?.relevance_score ?? "Not provided")}</p></div>
      <span class="text-[10px] font-bold px-2 py-1 rounded border ${status.classes}">${status.label}</span></div>
      <p class="text-xs text-slate-600">${escapeHtml(textOrFallback(item?.relevance_explanation))}</p>
      <div class="rounded-xl border p-3 ${statusClasses}"><p class="text-xs font-bold">Rules-based eligibility check: ${eligibilityStatus}</p><p class="text-[10px] mt-1">${escapeHtml(item?.eligibility_notice || "This is informational only; the responsible authority makes the decision.")}</p>${eligibilityMarkup}</div>
      <div><h4 class="text-xs font-bold text-slate-700 mb-1">Information to confirm</h4>${listMarkup(checks)}</div>
      <div class="flex flex-wrap gap-4">${officialLink(scheme.official_source_url)}
      <button type="button" data-scheme-detail="${escapeHtml(scheme.id)}" class="text-xs font-bold text-[#14532D] underline">View details</button></div>
    </article>`;
  }

  function recommendationState(message, { error = false, retry = false } = {}) {
    const state = byId("schemeRecommendationState");
    state.replaceChildren();
    state.className = `text-xs ${error ? "text-rose-700" : "text-slate-600"}`;
    state.textContent = message;
    if (retry) {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "ml-2 underline font-bold";
      button.textContent = "Retry";
      button.addEventListener("click", () => byId("schemeRecommendationForm").requestSubmit());
      state.append(" ", button);
    }
  }

  async function submitRecommendation(event) {
    event.preventDefault();
    if (recommendationRequest) return recommendationRequest;
    const category = byId("schemeBusinessCategory").value.trim();
    const costText = byId("schemeProjectCost").value.trim();
    if (category.length < 2) {
      recommendationState("Enter a business category with at least two characters.", { error: true });
      return;
    }
    const body = { business_category: category };
    const state = byId("schemeState").value.trim();
    const environment = byId("schemeEnvironment").value;
    if (state) body.state = state;
    if (environment) body.environment = environment;
    if (costText) {
      const cost = Number(costText);
      if (!Number.isFinite(cost) || cost <= 0) {
        recommendationState("Project cost must be greater than zero.", { error: true });
        return;
      }
      body.project_cost = cost;
    }
    const optionalNumbers = [
      ["schemeLoanAmount", "loan_amount", true],
      ["schemeApplicantAge", "applicant_age", false],
      ["schemeAnnualIncome", "annual_income", false],
    ];
    for (const [id, field, mustBePositive] of optionalNumbers) {
      const raw = byId(id)?.value.trim() || "";
      if (!raw) continue;
      const number = Number(raw);
      if (!Number.isFinite(number) || number < 0 || (mustBePositive && number === 0) || (field === "applicant_age" && (!Number.isInteger(number) || number > 120))) {
        recommendationState(`${field.replaceAll("_", " ")} has an invalid value.`, { error: true });
        return;
      }
      body[field] = number;
    }
    const sector = byId("schemeBusinessSector")?.value;
    if (sector) body.business_sector = sector;
    const greenfield = byId("schemeGreenfield")?.value;
    if (greenfield) body.is_greenfield = greenfield === "true";
    body.beneficiary_profile = [...document.querySelectorAll('input[name="schemeBeneficiary"]:checked')].map(input => input.value);

    const button = byId("schemeRecommendButton");
    button.disabled = true;
    byId("schemeRecommendationResults").replaceChildren();
    recommendationState("Finding potentially relevant schemes…");
    recommendationRequest = (async () => {
      try {
        const response = await UdyamAPI.post("schemes/recommend", body);
        const data = response?.data;
        if (response?.success !== true || !Array.isArray(data?.items)) throw new Error("The backend returned an unexpected recommendation response.");
        byId("schemeRecommendationResults").innerHTML = data.items.map(recommendationCard).join("");
        recommendationState(data.items.length ? (data.notice || "Matches are advisory only; confirm current requirements with the official authority.") : "No potentially relevant schemes were returned. This does not establish ineligibility.");
      } catch (error) {
        recommendationState(errorMessage(error) || "Recommendations could not be loaded. Check your connection and retry.", { error: true, retry: true });
      } finally {
        recommendationRequest = null;
        button.disabled = false;
      }
    })();
    return recommendationRequest;
  }

  function initialize() {
    if (initialized) return;
    initialized = true;
    byId("schemeSearch")?.addEventListener("input", renderCurrentPage);
    byId("schemeVerificationFilter")?.addEventListener("change", renderCurrentPage);
    byId("schemePrevious")?.addEventListener("click", () => {
      if (currentOffset <= 0) return;
      currentOffset = Math.max(0, currentOffset - PAGE_SIZE);
      void loadSchemes(true);
    });
    byId("schemeNext")?.addEventListener("click", () => {
      if (currentOffset + PAGE_SIZE >= totalItems) return;
      currentOffset += PAGE_SIZE;
      void loadSchemes(true);
    });
    byId("schemesCardsContainer")?.addEventListener("click", event => {
      const button = event.target.closest("[data-scheme-detail]");
      if (button?.dataset.schemeDetail) void openSchemeDetail(button.dataset.schemeDetail);
    });
    byId("schemeRecommendationResults")?.addEventListener("click", event => {
      const button = event.target.closest("[data-scheme-detail]");
      if (button?.dataset.schemeDetail) void openSchemeDetail(button.dataset.schemeDetail);
    });
    byId("schemeRecommendationForm")?.addEventListener("submit", submitRecommendation);
    byId("schemeDetailClose")?.addEventListener("click", () => byId("schemeDetailModal").classList.add("hidden"));
    byId("schemeDetailModal")?.addEventListener("click", event => {
      if (event.target === byId("schemeDetailModal")) byId("schemeDetailModal").classList.add("hidden");
    });
    document.addEventListener("keydown", event => {
      if (event.key === "Escape") byId("schemeDetailModal")?.classList.add("hidden");
    });
  }

  window.loadSchemes = loadSchemes;
  window.openSchemeDetail = openSchemeDetail;
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", initialize, { once: true });
  else initialize();
})();
