(function () {
  "use strict";
  const languages = { en: "English", hi: "Hindi", ur: "Urdu", mr: "Marathi" };
  const types = { investment: "Investment", profit: "Monthly profit", emi: "EMI", break_even: "Break-even" };
  const eventNames = { plan_created: "Plan created", plan_updated: "Plan updated", calculation_saved: "Calculation saved", business_saved: "Business saved" };
  const lists = ["dashRecentPlans", "dashUpdatedPlans", "dashRecentCalculations", "dashActivity"];
  let pending = null, generation = 0, queued = false;
  const byId = id => document.getElementById(id);
  function set(id, value) { const el = byId(id); if (el) el.textContent = value == null || value === "" ? "Not available" : String(value); }
  function money(value) {
    if (value == null || value === "" || !Number.isFinite(Number(value))) return "Not available";
    return new Intl.NumberFormat("en-IN", {style:"currency", currency:"INR", maximumFractionDigits:2}).format(Number(value));
  }
  function date(value) {
    const d = new Date(value);
    return value && Number.isFinite(d.getTime()) ? new Intl.DateTimeFormat("en-IN", {dateStyle:"medium", timeStyle:"short", timeZone:"Asia/Kolkata"}).format(d) + " IST" : "Date unavailable";
  }
  function status(message, retry = false) {
    set("dashboardDataStatus", message);
    const b = byId("dashboardRetry"); if (b) b.hidden = !retry;
  }
  function listMessage(id, message) { const el = byId(id); if (el) { el.replaceChildren(); el.textContent = message; } }
  function reset(message) {
    ["dashSavedBusinessCount","dashPlanStatsCount","dashSavedPlansCount","dashRecentActivity","dashFinancialInvestment","dashFinancialRevenue","dashFinancialExpenses","dashFinancialProfit"].forEach(id => set(id, message));
    lists.forEach(id => listMessage(id, message));
    set("dashFinancialSource", message);
    set("dashFinancialNote", message);
  }
  function row(list, title, detail, action) {
    const item = document.createElement("div"); item.className = "dashboard-work-row";
    const text = document.createElement("div"), name = document.createElement("strong"), meta = document.createElement("small");
    name.textContent = title; meta.textContent = detail; text.append(name, meta); item.append(text);
    if (action) {
      const button = document.createElement("button"); button.type = "button"; button.textContent = "Open";
      button.setAttribute("aria-label", "Open " + title); button.addEventListener("click", action); item.append(button);
    }
    list.append(item);
  }
  function showList(id, items, empty, render) {
    const el = byId(id); if (!el) return;
    el.replaceChildren();
    if (!Array.isArray(items)) { el.textContent = "Unavailable"; return; }
    if (!items.length) { el.textContent = empty; return; }
    items.forEach(item => render(el, item));
  }
  function openPlan(id) { window.switchView?.("plans"); void window.openBusinessPlan?.(id); }
  function openCalculation(id) { window.switchView?.("planner"); void window.openFinancialHistoryRecord?.(id); }
  function render(data) {
    const c = data.counts || {};
    for (const [id, value] of [["dashSavedBusinessCount",c.saved_businesses],["dashPlanStatsCount",c.business_plans],["dashSavedPlansCount",c.business_plans]]) {
      set(id, Number.isInteger(value) && value >= 0 ? value : "Unavailable");
    }
    const f = data.latest_plan_financials;
    set("dashFinancialSource", f ? "Latest saved plan: " + (f.plan_title || "Untitled") : "No saved plan");
    for (const [id,key] of [["dashFinancialInvestment","required_investment"],["dashFinancialRevenue","estimated_monthly_revenue"],["dashFinancialExpenses","estimated_monthly_expenses"],["dashFinancialProfit","estimated_monthly_profit"]]) set(id, money(f?.[key]));
    set("dashFinancialNote", f ? "Estimates from your latest updated plan. Actual results may differ." : "Save a business plan to see its financial estimates.");
    const planRow = (updated) => (el, p) => {
      const progress = Number.isInteger(p.sections_recorded) && Number.isInteger(p.sections_total)
        ? " · " + p.sections_recorded + "/" + p.sections_total + " sections recorded" : "";
      row(el, p.title || "Untitled plan", date(updated ? p.updated_at : p.created_at) + progress, () => openPlan(p.id));
    };
    showList("dashRecentPlans", data.recent_plans, "No saved plans yet.", planRow(false));
    showList("dashUpdatedPlans", data.updated_plans, "No updated plans yet.", planRow(true));
    showList("dashRecentCalculations", data.recent_calculations, "No saved calculations yet.",
      (el,r) => row(el, types[r.record_type] || "Calculation", date(r.created_at), () => openCalculation(r.id)));
    showList("dashActivity", data.activity, "No recorded activity yet.",
      (el,e) => row(el, eventNames[e.kind] || "Account activity", (e.kind === "calculation_saved" ? types[e.title] || "Calculation" : e.title || "") + " · " + date(e.at), null));
    const latest = Array.isArray(data.activity) ? data.activity[0] : null;
    set("dashRecentActivity", latest ? date(latest.at) : "No recorded activity");
  }
  function loadDashboardData(force = false) {
    if (pending) { if (force) queued = true; return pending; }
    const current = generation;
    reset("Loading…"); set("dashboardProfileStatus", "Loading account…"); status("Loading your account…");
    const request = (async () => {
      try {
        const profile = await UdyamAPI.get("users/me");
        if (current !== generation) return;
        if (profile?.success !== true || !profile.data?.id) throw new Error("Invalid profile");
        set("dashboardWelcome", profile.data.full_name ? "Welcome, " + profile.data.full_name : "Welcome to Udyam Setu");
        set("dashAccountName", profile.data.full_name || "Not provided");
        set("dashPreferredLanguage", languages[profile.data.preferred_language] || "Not provided");
        set("dashboardProfileStatus", "Account data loaded");
        const result = await UdyamAPI.get("dashboard/summary");
        if (current !== generation) return;
        if (result?.success !== true || !result.data?.counts) throw new Error("Invalid summary");
        render(result.data); status("Account dashboard loaded.");
      } catch (error) {
        if (current !== generation) return;
        const unauthorized = error?.status === 401 || error?.category === "unauthorized";
        reset(unauthorized ? "Sign in to view" : "Unavailable");
        set("dashboardProfileStatus", unauthorized ? "Sign in required" : "Dashboard unavailable");
        if (unauthorized) {
          set("dashboardWelcome", "Welcome to Udyam Setu"); set("dashAccountName", "Sign in to view"); set("dashPreferredLanguage", "Sign in to view");
        }
        status(unauthorized ? "Sign in to view your private dashboard." : "Dashboard data could not be loaded. Please retry.", !unauthorized);
      }
    })();
    pending = request;
    void request.finally(() => {
      if (pending !== request) return;
      pending = null;
      if (queued) { queued = false; void loadDashboardData(); }
    });
    return request;
  }
  function initialize() {
    const original = window.switchView;
    if (typeof original === "function") window.switchView = function(view, ...args) {
      const result = original.apply(this, [view, ...args]);
      if (view === "dashboard") {
        void loadDashboardData(true);
        window.loadBusinessDiscoveryData?.().finally(() => window.renderDashboardCards?.());
      }
      return result;
    };
    document.querySelectorAll("[data-dash-view]").forEach(b => b.addEventListener("click", () => window.switchView?.(b.dataset.dashView)));
    for (const event of ["udyam:business-plans-changed", "udyam:saved-businesses-changed", "udyam:financial-history-changed"]) {
      window.addEventListener(event, () => { if (byId("view-dashboard")?.classList.contains("active")) void loadDashboardData(true); });
    }
    window.addEventListener("udyam:auth-changed", () => {
      generation++; pending = null; queued = false;
      reset("Sign in to view"); set("dashAccountName", "Sign in to view"); set("dashPreferredLanguage", "Sign in to view");
      set("dashboardWelcome", "Welcome to Udyam Setu");
      if (byId("view-dashboard")?.classList.contains("active")) void loadDashboardData();
    });
    if (byId("view-dashboard")?.classList.contains("active")) void loadDashboardData();
  }
  window.refreshDashboardData = () => loadDashboardData(true);
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", initialize, {once:true});
  else initialize();
})();
