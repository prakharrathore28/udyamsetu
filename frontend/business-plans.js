(function () {
  "use strict";

  const state = { items: [], total: 0, offset: 0, limit: 20, pending: null, loading: false };
  const languages = ["en", "hi", "ur", "mr"];
  const languageNames = { en: "English", hi: "Hindi", ur: "Urdu", mr: "Marathi" };
  const money = new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 2 });

  function byId(id) { return document.getElementById(id); }
  function text(value) { return value === null || value === undefined || value === "" ? "—" : String(value); }
  function formatMoney(value) {
    const amount = Number(value);
    return Number.isFinite(amount) ? money.format(amount) : "Not provided";
  }
  function message(error, fallback) {
    if (error?.status === 401 || error?.category === "unauthorized") return "Sign in to view and manage your saved business plans.";
    if (error?.status === 403 || error?.category === "forbidden") return "You do not have permission to access this plan.";
    if (error?.status === 404) return "This business plan was not found or is no longer available.";
    if (error?.status === 422 || error?.category === "validation") return error.message || "Review the required fields and try again.";
    return error?.message || fallback;
  }
  function setCount(count) {
    const node = byId("dashSavedPlansCount");
    if (node) node.textContent = `${count} Saved`;
  }
  function setStatus(id, value, kind = "info") {
    const node = byId(id);
    if (!node) return;
    node.textContent = value;
    node.className = `mt-3 text-xs ${kind === "error" ? "text-rose-700" : kind === "success" ? "text-emerald-700" : "text-slate-600"}`;
    node.hidden = !value;
  }
  function section() { return byId("view-plans"); }
  function escapeHtml(value) {
    return String(value ?? "").replace(/[&<>"']/g, ch => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[ch]);
  }

  function buildManualForm() {
    const view = section();
    if (!view || byId("manualPlanDetails")) return;
    const button = view.querySelector(".max-w-7xl > .bg-white button");
    if (button) {
      button.onclick = () => { const panel = byId("manualPlanDetails"); panel.open = !panel.open; panel.scrollIntoView({ behavior: "smooth", block: "start" }); };
      button.innerHTML = '<span class="material-symbols-outlined text-sm">edit_note</span><span>Create Manual Plan</span>';
    }
    const details = document.createElement("details");
    details.id = "manualPlanDetails";
    details.className = "bg-white p-6 rounded-2xl border border-slate-200 shadow-xs";
    details.innerHTML = `
      <summary class="cursor-pointer text-sm font-bold text-[#14532D]">Manual business plan form</summary>
      <p class="mt-2 text-xs text-slate-600">Enter your own plan content and estimates. Financial figures are saved as user provided; this form does not use Gemini.</p>
      <form id="manualPlanForm" class="mt-4 space-y-5">
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
          ${input("manualTitle", "Plan title", "text", true, "maxlength=180")}
          ${select("manualLanguage", "Language")}
          ${input("manualBusinessName", "Business name", "text", true, "maxlength=160")}
          ${input("manualBusinessCategory", "Business category", "text", true, "maxlength=120")}
        </div>
        <div class="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
          ${area("manualOverview", "Business overview", true, "minlength=10 maxlength=4000")}
          ${area("manualTargetCustomers", "Target customers", true, "minlength=3 maxlength=2000")}
          ${area("manualMarketOpportunity", "Market opportunity", true, "minlength=10 maxlength=4000")}
          ${area("manualProducts", "Products or services (one per line)", true, "minlength=1")}
        </div>
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
          ${moneyInput("manualInvestment", "Required startup investment (₹)")}
          ${area("manualEquipment", "Equipment requirements (one per line)", false)}
          ${moneyInput("manualExpenses", "Estimated monthly expenses (₹)")}
          ${moneyInput("manualRevenue", "Estimated monthly revenue (₹)")}
          ${moneyInput("manualProfit", "Estimated monthly operating profit (₹)")}
        </div>
        <div class="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
          ${area("manualMarketing", "Marketing strategy", true, "minlength=10 maxlength=4000")}
          ${area("manualOperations", "Operational plan", true, "minlength=10 maxlength=4000")}
          ${area("manualRisks", "Risks and challenges (one per line)", true)}
          ${area("manualMitigations", "Mitigation strategies (one per line)", true)}
          ${area("manualFunding", "Funding requirements", true, "minlength=5 maxlength=2000")}
          ${area("manualRoadmap", "Implementation roadmap (one step per line)", true)}
          ${area("manualAssumptions", "Assumptions (optional, one per line)", false)}
        </div>
        <p class="text-[10px] text-slate-500">Financial figure provenance is recorded as user provided. No government scheme references or eligibility claims are added.</p>
        <div class="flex flex-wrap items-center gap-3">
          <button id="manualPlanSubmit" type="submit" class="px-5 py-2.5 rounded-xl bg-[#228B45] hover:bg-[#14532D] text-white text-xs font-bold">Save manual plan</button>
          <button type="button" onclick="document.getElementById('manualPlanDetails').open=false" class="px-4 py-2.5 rounded-xl border border-slate-300 text-xs font-semibold text-slate-700">Cancel</button>
          <p id="manualPlanStatus" class="text-xs" role="status" aria-live="polite"></p>
        </div>
      </form>`;
    const header = view.querySelector(".max-w-7xl > .bg-white");
    const cards = byId("plansCardsContainer");
    header?.insertAdjacentElement("afterend", details);
    if (cards) cards.insertAdjacentElement("beforebegin", details);
    details.addEventListener("toggle", () => { if (details.open) details.scrollIntoView({ behavior: "smooth", block: "start" }); });
    byId("manualPlanForm")?.addEventListener("submit", createManualPlan);
  }
  function input(id, label, type, required, attrs = "") {
    return `<label class="block font-semibold text-slate-700">${label}<input id="${id}" type="${type}" ${required ? "required" : ""} ${attrs} class="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2"></label>`;
  }
  function area(id, label, required, attrs = "") {
    return `<label class="block font-semibold text-slate-700">${label}<textarea id="${id}" ${required ? "required" : ""} ${attrs} rows="3" class="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2"></textarea></label>`;
  }
  function select(id, label) {
    return `<label class="block font-semibold text-slate-700">${label}<select id="${id}" class="mt-1 w-full rounded-xl border border-slate-300 bg-white px-3 py-2">${languages.map(code => `<option value="${code}">${languageNames[code]}</option>`).join("")}</select></label>`;
  }
  function moneyInput(id, label) {
    return `<label class="block font-semibold text-slate-700">${label}<input id="${id}" type="number" min="0" step="0.01" required class="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2"><input id="${id}Basis" type="text" value="Entered by the user; not independently verified." maxlength="300" required aria-label="Basis for ${label}" class="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 font-normal"></label>`;
  }
  function lines(id, required = false) {
    const values = (byId(id)?.value || "").split(/\r?\n/).map(value => value.trim()).filter(Boolean);
    if (required && values.length === 0) throw new Error("Add at least one item in each required list field.");
    return values;
  }
  function readAmount(id) {
    const raw = byId(id)?.value.trim() || "";
    const value = Number(raw);
    if (raw === "" || !Number.isFinite(value) || value < 0) throw new Error("Enter a valid amount of zero or more for each financial figure.");
    return value;
  }
  function figure(id) {
    return { amount: readAmount(id), source: "user_provided", basis: byId(`${id}Basis`).value.trim() };
  }
  async function createManualPlan(event) {
    event.preventDefault();
    const form = event.currentTarget;
    if (!form.reportValidity()) return;
    const button = byId("manualPlanSubmit");
    button.disabled = true;
    setStatus("manualPlanStatus", "Saving your plan…");
    try {
      const planData = {
        business_name: byId("manualBusinessName").value.trim(),
        business_category: byId("manualBusinessCategory").value.trim(),
        business_overview: byId("manualOverview").value.trim(),
        target_customers: byId("manualTargetCustomers").value.trim(),
        market_opportunity: byId("manualMarketOpportunity").value.trim(),
        products_services: lines("manualProducts", true),
        required_investment: figure("manualInvestment"),
        equipment_requirements: lines("manualEquipment"),
        estimated_monthly_expenses: figure("manualExpenses"),
        estimated_monthly_revenue: figure("manualRevenue"),
        estimated_monthly_profit: figure("manualProfit"),
        marketing_strategy: byId("manualMarketing").value.trim(),
        operational_plan: byId("manualOperations").value.trim(),
        risks_and_challenges: lines("manualRisks", true),
        mitigation_strategies: lines("manualMitigations", true),
        funding_requirements: byId("manualFunding").value.trim(),
        potential_relevant_schemes: [],
        implementation_roadmap: lines("manualRoadmap", true),
        assumptions: lines("manualAssumptions"),
      };
      const response = await UdyamAPI.post("business-plans", {
        title: byId("manualTitle").value.trim(),
        language: byId("manualLanguage").value,
        plan_data: planData,
      });
      if (response?.success !== true || !response.data?.id) throw new Error("The backend did not confirm that the plan was saved.");
      form.reset();
      setStatus("manualPlanStatus", "Manual business plan saved.", "success");
      await loadPlans(true);
      window.dispatchEvent(new Event("udyam:business-plans-changed"));
      await openPlan(response.data.id);
    } catch (error) {
      setStatus("manualPlanStatus", message(error, "The manual plan could not be saved."), "error");
    } finally {
      button.disabled = false;
    }
  }

  function renderPlans() {
    const container = byId("plansCardsContainer");
    if (!container) return;
    if (state.loading) {
      container.innerHTML = '<div class="md:col-span-2 rounded-2xl border border-slate-200 bg-white p-6 text-sm text-slate-600" role="status">Loading your saved plans…</div>';
      return;
    }
    if (state.error) {
      container.innerHTML = `<div class="md:col-span-2 rounded-2xl border border-rose-200 bg-white p-6"><p class="text-sm text-rose-700">${escapeHtml(state.error)}</p><button onclick="loadBusinessPlans()" class="mt-3 rounded-xl bg-[#228B45] px-4 py-2 text-xs font-bold text-white">Retry</button></div>`;
      return;
    }
    if (!state.items.length) {
      container.innerHTML = '<div class="md:col-span-2 rounded-2xl border border-slate-200 bg-white p-6 text-sm text-slate-600">No saved business plans yet. Create a manual plan or use the planner.</div>';
      return;
    }
    container.innerHTML = state.items.map(plan => {
      const data = plan.plan_data || {};
      const updated = plan.updated_at || plan.created_at;
      const date = updated ? new Date(updated).toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric" }) : "—";
      return `<article class="bg-white rounded-2xl border border-slate-200 p-6 flex flex-col justify-between shadow-xs">
        <div><div class="flex items-center justify-between gap-2 mb-2"><span class="text-xs font-bold text-[#14532D] bg-[#EAF5EC] px-2 py-0.5 rounded">${escapeHtml(text(data.business_category))}</span><span class="text-xs text-slate-400">Updated: ${escapeHtml(date)}</span></div>
        <h3 class="text-base font-bold text-[#14532D] mb-1">${escapeHtml(plan.title)}</h3><p class="text-xs text-slate-500 mb-3">${escapeHtml(text(data.business_name))} · ${escapeHtml(languageNames[plan.language] || plan.language || "Language unavailable")}</p>
        <div class="grid grid-cols-2 gap-2 p-3 bg-[#F5F7F5] rounded-xl text-xs mb-3"><div><span class="text-slate-500 block text-[10px]">Startup investment</span><span class="font-bold text-slate-900">${escapeHtml(formatMoney(data.required_investment?.amount))}</span></div><div><span class="text-slate-500 block text-[10px]">Monthly operating profit</span><span class="font-bold text-[#228B45]">${escapeHtml(formatMoney(data.estimated_monthly_profit?.amount))}</span></div></div></div>
        <div class="pt-3 border-t border-slate-100 flex flex-wrap items-center justify-between gap-2 text-xs"><button data-plan-action="open" data-plan-id="${escapeHtml(plan.id)}" class="text-[#228B45] hover:text-[#14532D] font-semibold">View / edit</button><button data-plan-action="download" data-plan-id="${escapeHtml(plan.id)}" class="px-3 py-2 rounded-xl border border-slate-300 text-slate-700 font-semibold">Download JSON</button><button data-plan-action="delete" data-plan-id="${escapeHtml(plan.id)}" class="text-rose-600 hover:text-rose-800 font-semibold">Delete</button></div></article>`;
    }).join("");
    container.querySelectorAll("[data-plan-action]").forEach(button => button.addEventListener("click", () => {
      const id = button.dataset.planId;
      if (button.dataset.planAction === "open") openBusinessPlan(id);
      else if (button.dataset.planAction === "download") downloadBusinessPlan(id);
      else if (button.dataset.planAction === "delete") deleteBusinessPlan(id);
    }));
    const pages = Math.ceil(state.total / state.limit);
    const current = Math.floor(state.offset / state.limit) + 1;
    let pager = byId("plansPagination");
    if (!pager) { pager = document.createElement("div"); pager.id = "plansPagination"; container.insertAdjacentElement("afterend", pager); }
    pager.className = "flex items-center justify-end gap-3 text-xs text-slate-600";
    pager.innerHTML = `<span>${state.total} plan${state.total === 1 ? "" : "s"} · Page ${current} of ${Math.max(pages, 1)}</span><button ${state.offset === 0 ? "disabled" : ""} onclick="pageBusinessPlans(-1)" class="rounded-lg border border-slate-300 px-3 py-2 disabled:opacity-40">Previous</button><button ${state.offset + state.limit >= state.total ? "disabled" : ""} onclick="pageBusinessPlans(1)" class="rounded-lg border border-slate-300 px-3 py-2 disabled:opacity-40">Next</button>`;
    setCount(state.total);
  }
  async function loadPlans(force = false) {
    if (state.pending && !force) return state.pending;
    state.loading = true; state.error = ""; renderPlans();
    const query = new URLSearchParams({ limit: String(state.limit), offset: String(state.offset) });
    const promise = UdyamAPI.get(`business-plans?${query}`)
      .then(response => {
        if (response?.success !== true || !Array.isArray(response.data?.items)) throw new Error("The backend returned an invalid saved-plan list.");
        state.items = response.data.items; state.total = Number(response.data.total) || 0;
      })
      .catch(error => { state.error = message(error, "Saved business plans could not be loaded."); })
      .finally(() => { state.loading = false; state.pending = null; renderPlans(); });
    state.pending = promise;
    return promise;
  }
  async function openPlan(id) {
    try {
      const response = await UdyamAPI.get(`business-plans/${encodeURIComponent(id)}`);
      if (response?.success !== true || !response.data?.id) throw new Error("The backend returned an invalid plan.");
      showPlanDialog(response.data);
    } catch (error) { window.alert(message(error, "This plan could not be opened.")); }
  }
  function showPlanDialog(plan) {
    let dialog = byId("businessPlanDialog");
    if (!dialog) { dialog = document.createElement("dialog"); dialog.id = "businessPlanDialog"; dialog.className = "w-[min(94vw,900px)] max-h-[90vh] overflow-auto rounded-2xl p-0 shadow-2xl backdrop:bg-slate-900/40"; document.body.appendChild(dialog); }
    const data = plan.plan_data || {};
    dialog.innerHTML = `<div class="p-5 sm:p-7"><div class="flex items-start justify-between gap-4"><div><span class="text-[10px] font-bold uppercase tracking-wider text-[#228B45]">Saved plan</span><h2 class="mt-1 text-xl font-black text-[#14532D]">${escapeHtml(plan.title)}</h2></div><button type="button" onclick="document.getElementById('businessPlanDialog').close()" class="rounded-lg border border-slate-300 px-3 py-1 text-sm">Close</button></div>
      <form id="editBusinessPlanForm" class="mt-5 grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs"><label class="font-semibold text-slate-700">Plan title<input id="editPlanTitle" value="${escapeHtml(plan.title)}" required minlength="2" maxlength="180" class="mt-1 w-full rounded-xl border border-slate-300 px-3 py-2"></label><label class="font-semibold text-slate-700">Language<select id="editPlanLanguage" class="mt-1 w-full rounded-xl border border-slate-300 bg-white px-3 py-2">${languages.map(lang => `<option value="${lang}" ${plan.language === lang ? "selected" : ""}>${languageNames[lang]}</option>`).join("")}</select></label><div class="sm:col-span-2 flex flex-wrap gap-2"><button id="editPlanSubmit" class="rounded-xl bg-[#228B45] px-4 py-2 font-bold text-white">Save title and language</button><p id="editPlanStatus" role="status" aria-live="polite"></p></div></form>
      <h3 class="mt-6 text-sm font-bold text-[#14532D]">Stored plan data</h3><pre class="mt-2 max-h-[52vh] overflow-auto whitespace-pre-wrap break-words rounded-xl bg-[#F5F7F5] p-4 text-xs text-slate-700">${escapeHtml(JSON.stringify(data, null, 2))}</pre></div>`;
    dialog.querySelector("#editBusinessPlanForm").addEventListener("submit", async event => {
      event.preventDefault();
      const submit = byId("editPlanSubmit"); submit.disabled = true; setStatus("editPlanStatus", "Saving changes…");
      try {
        const response = await UdyamAPI.put(`business-plans/${encodeURIComponent(plan.id)}`, { title: byId("editPlanTitle").value.trim(), language: byId("editPlanLanguage").value });
        if (response?.success !== true) throw new Error("The backend did not confirm the plan update.");
        setStatus("editPlanStatus", "Plan updated.", "success");
        await loadPlans(true);
        window.dispatchEvent(new Event("udyam:business-plans-changed"));
        showPlanDialog(response.data);
      } catch (error) { setStatus("editPlanStatus", message(error, "The plan could not be updated."), "error"); }
      finally { if (byId("editPlanSubmit")) byId("editPlanSubmit").disabled = false; }
    });
    if (!dialog.open) dialog.showModal();
  }
  async function deletePlan(id) {
    if (!window.confirm("Delete this saved business plan? This cannot be undone.")) return;
    try {
      const response = await UdyamAPI.delete(`business-plans/${encodeURIComponent(id)}`);
      if (response?.success !== true) throw new Error("The backend did not confirm deletion.");
      await loadPlans(true);
      window.dispatchEvent(new Event("udyam:business-plans-changed"));
    } catch (error) { window.alert(message(error, "The plan could not be deleted.")); }
  }
  async function downloadPlan(id) {
    try {
      const response = await UdyamAPI.get(`business-plans/${encodeURIComponent(id)}`);
      const plan = response?.data;
      if (response?.success !== true || !plan?.id) throw new Error("The backend returned an invalid plan.");
      const blob = new Blob([JSON.stringify(plan, null, 2)], { type: "application/json;charset=utf-8" });
      const url = URL.createObjectURL(blob); const anchor = document.createElement("a");
      anchor.href = url; anchor.download = `${String(plan.title || "business-plan").replace(/[^a-z0-9_-]+/gi, "-").replace(/^-|-$/g, "") || "business-plan"}.json`;
      document.body.appendChild(anchor); anchor.click(); anchor.remove(); URL.revokeObjectURL(url);
    } catch (error) { window.alert(message(error, "Plan export could not be created.")); }
  }

  function showManualPlanForm() {
    if (typeof window.switchView === "function") window.switchView("plans");
    const panel = byId("manualPlanDetails"); if (panel) { panel.open = true; panel.scrollIntoView({ behavior: "smooth", block: "start" }); }
    const name = byId("inpBizName")?.value.trim() || "";
    const category = byId("inpBizCat")?.value || "";
    if (name) byId("manualBusinessName").value = name;
    if (category) byId("manualBusinessCategory").value = category;
    const total = Number(byId("inpCapEx")?.value);
    const expenses = Number(byId("inpOpEx")?.value);
    const revenue = Number(byId("inpRevenue")?.value);
    const profitText = byId("outProfit")?.textContent || "";
    const profit = Number(profitText.replace(/[^\d.-]/g, ""));
    if (Number.isFinite(total) && total > 0) byId("manualInvestment").value = String(total);
    if (Number.isFinite(expenses) && expenses > 0) byId("manualExpenses").value = String(expenses);
    if (Number.isFinite(revenue) && revenue > 0) byId("manualRevenue").value = String(revenue);
    if (Number.isFinite(profit)) byId("manualProfit").value = String(profit);
  }
  async function generateCurrentPlan() {
    const statusId = "generatePlanStatus"; const button = byId("generateBusinessPlanButton");
    const name = byId("inpBizName")?.value.trim() || ""; const category = byId("inpBizCat")?.value.trim() || "";
    const targetCustomers = byId("planTargetCustomers")?.value.trim() || "";
    if (name.length < 2 || category.length < 2) { setStatus(statusId, "Enter a business name and category first.", "error"); return; }
    const ids = ["inpEquipmentCost", "inpSetupCost", "inpInitialInventory", "inpLicenseCost", "inpWorkingCapital", "inpRevenue", "inpRawMaterialExpenses", "inpRent", "inpElectricity", "inpSalaries", "inpTransportation", "inpOtherExpenses"];
    const numbers = {};
    for (const id of ids) {
      const raw = byId(id)?.value.trim() || "";
      const amount = Number(raw);
      if (raw === "" || !Number.isFinite(amount) || amount < 0) { setStatus(statusId, "Fill in the investment costs, monthly revenue, and every monthly expense before generating.", "error"); return; }
      numbers[id] = amount;
    }
    const language = languages.includes(byId("langSelect")?.value) ? byId("langSelect").value : "en";
    const payload = {
      business_name: name, business_category: category, language,
      ...(targetCustomers ? { target_customers: targetCustomers } : {}),
      investment_inputs: {
        equipment_cost: numbers.inpEquipmentCost, setup_cost: numbers.inpSetupCost, initial_inventory: numbers.inpInitialInventory,
        license_and_registration_cost: numbers.inpLicenseCost, working_capital: numbers.inpWorkingCapital,
      },
      monthly_financial_inputs: {
        monthly_revenue: numbers.inpRevenue, raw_material_expenses: numbers.inpRawMaterialExpenses,
        rent: numbers.inpRent, electricity: numbers.inpElectricity, salaries: numbers.inpSalaries,
        transportation: numbers.inpTransportation, other_expenses: numbers.inpOtherExpenses,
      },
    };
    button.disabled = true; setStatus(statusId, "Requesting an AI generated plan… The backend saves it only after successful generation.");
    try {
      const response = await UdyamAPI.post("business-plans/generate", payload, { timeoutMs: 125000 });
      if (response?.success !== true || !response.data?.id) throw new Error("The backend did not return a saved generated plan.");
      setStatus(statusId, "The backend generated and saved this plan.", "success");
      await loadPlans(true); await openPlan(response.data.id);
      window.dispatchEvent(new Event("udyam:business-plans-changed"));
    } catch (error) {
      setStatus(statusId, error?.status === 503 ? "AI plan generation is unavailable right now (HTTP 503). No generated plan was saved. You can still save a manual plan or retry later." : message(error, "AI plan generation failed. No generated content is shown as a result."), "error");
    } finally { button.disabled = false; }
  }
  function addGenerationControls() {
    const save = document.querySelector('#view-planner button[onclick="saveCurrentPlan()"]');
    if (save && !byId("generateBusinessPlanButton")) {
      const button = document.createElement("button"); button.id = "generateBusinessPlanButton"; button.type = "button";
      button.className = "px-5 py-2.5 rounded-xl border border-[#228B45] text-[#14532D] hover:bg-[#EAF5EC] text-xs font-bold";
      button.textContent = "Generate with AI"; button.addEventListener("click", generateCurrentPlan);
      save.insertAdjacentElement("afterend", button);
      const status = document.createElement("p"); status.id = "generatePlanStatus"; status.className = "text-xs"; status.setAttribute("role", "status"); status.setAttribute("aria-live", "polite");
      save.parentElement.appendChild(status);
    }
    const category = byId("inpBizCat")?.closest("div");
    if (category && !byId("planTargetCustomers")) {
      category.insertAdjacentHTML("afterend", '<label class="block text-xs font-semibold text-slate-700">Target customers (optional for AI plan)<input id="planTargetCustomers" maxlength="1000" class="mt-1 w-full text-xs px-3 py-2 rounded-xl border border-slate-300"></label>');
    }
    const pdfButton = document.querySelector('#view-planner button[onclick="downloadReportPDF()"]');
    if (pdfButton) { pdfButton.onclick = showManualPlanForm; pdfButton.innerHTML = '<span class="material-symbols-outlined text-sm">save</span><span>Save as Manual Plan</span>'; }
  }
  function initialize() {
    const view = section(); if (!view) return;
    buildManualForm(); addGenerationControls();
    const status = document.createElement("p"); status.id = "plansListStatus"; status.className = "sr-only"; status.setAttribute("role", "status"); status.setAttribute("aria-live", "polite");
    byId("plansCardsContainer")?.insertAdjacentElement("beforebegin", status);
    if (typeof window.switchView === "function") {
      const original = window.switchView;
      window.switchView = function (viewName, ...args) {
        const result = original.call(this, viewName, ...args);
        if (viewName === "plans") void loadPlans();
        return result;
      };
    }
    void loadPlans();
  }

  window.renderPlans = () => { void loadPlans(); };
  window.loadBusinessPlans = () => { state.offset = 0; return loadPlans(true); };
  window.pageBusinessPlans = delta => { state.offset = Math.max(0, state.offset + Number(delta) * state.limit); return loadPlans(true); };
  window.openBusinessPlan = openPlan;
  window.deleteBusinessPlan = deletePlan;
  window.downloadBusinessPlan = downloadPlan;
  window.saveCurrentPlan = showManualPlanForm;
  window.downloadReportPDF = showManualPlanForm;
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", initialize, { once: true });
  else initialize();
})();
