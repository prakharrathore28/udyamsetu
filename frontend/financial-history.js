(function () {
  "use strict";

  const labels = {
    investment: "Startup investment",
    profit: "Monthly profit",
    emi: "Loan EMI",
    break_even: "Break-even",
  };
  let loading = false;
  let deleting = false;
  let loadSequence = 0;
  let detailSequence = 0;

  function element(id) { return document.getElementById(id); }
  function setStatus(message, kind = "info") {
    const target = element("financialHistoryStatus");
    if (!target) return;
    target.textContent = message;
    target.className = `text-xs ${kind === "error" ? "text-rose-700" : kind === "success" ? "text-emerald-700" : "text-slate-600"}`;
    target.setAttribute("aria-busy", kind === "loading" ? "true" : "false");
  }
  function labelize(value) {
    return String(value).replaceAll("_", " ").replace(/\b\w/g, letter => letter.toUpperCase());
  }
  function displayValue(key, value) {
    if (value === null || value === undefined) return "—";
    if (typeof value === "number" && /(cost|amount|revenue|expense|profit|investment|repayment|interest|emi|price|capital|rent|salary|electricity|transportation)/i.test(key)) {
      return new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 2 }).format(value);
    }
    if (typeof value === "object") return JSON.stringify(value, null, 2);
    return String(value);
  }
  function addDataBlock(parent, heading, data) {
    const section = document.createElement("section");
    section.className = "mt-3";
    const title = document.createElement("h4");
    title.className = "text-xs font-bold text-[#14532D] mb-1";
    title.textContent = heading;
    section.append(title);
    const list = document.createElement("dl");
    list.className = "grid grid-cols-1 sm:grid-cols-2 gap-x-4 gap-y-1 text-[11px] text-slate-700";
    for (const [key, value] of Object.entries(data || {})) {
      const row = document.createElement("div");
      row.className = "flex flex-col sm:flex-row sm:justify-between gap-1 border-b border-slate-100 py-1";
      const term = document.createElement("dt");
      term.className = "font-semibold";
      term.textContent = labelize(key);
      const description = document.createElement("dd");
      description.className = "sm:text-right whitespace-pre-wrap break-words";
      description.textContent = displayValue(key, value);
      row.append(term, description);
      list.append(row);
    }
    section.append(list);
    parent.append(section);
  }

  async function openDetail(id) {
    const requestId = ++detailSequence;
    const box = element("financialHistoryDetail");
    box.replaceChildren();
    box.classList.remove("hidden");
    const loading = document.createElement("p");
    loading.className = "text-xs text-slate-500";
    loading.textContent = "Loading calculation details…";
    box.append(loading);
    try {
      const response = await UdyamAPI.get(`financial-history/${encodeURIComponent(id)}`);
      if (requestId !== detailSequence) return;
      const record = response?.data;
      if (response?.success !== true || !record) throw new Error("invalid response");
      box.replaceChildren();
      const heading = document.createElement("h3");
      heading.className = "text-sm font-bold text-[#14532D]";
      heading.textContent = `${labels[record.record_type] || "Saved calculation"} details`;
      const when = document.createElement("p");
      when.className = "text-[11px] text-slate-500 mt-1";
      const date = new Date(record.created_at);
      when.textContent = Number.isNaN(date.getTime()) ? "Date unavailable" : date.toLocaleString();
      box.append(heading, when);
      addDataBlock(box, "Original inputs", record.inputs);
      addDataBlock(box, "Calculation results", record.results);
    } catch (error) {
      if (requestId !== detailSequence) return;
      box.replaceChildren();
      const message = document.createElement("p");
      message.className = "text-xs text-rose-700";
      message.textContent = error?.category === "unauthorized"
        ? "Sign in again to view this calculation."
        : "Calculation details could not be loaded. Refresh history and retry.";
      box.append(message);
    }
  }

  async function deleteRecord(record) {
    if (deleting || !window.confirm("Delete this saved financial calculation? This cannot be undone.")) return;
    deleting = true;
    setStatus("Deleting the saved calculation…", "loading");
    try {
      await UdyamAPI.delete(`financial-history/${encodeURIComponent(record.id)}`);
      window.dispatchEvent?.(new Event("udyam:financial-history-changed"));
      const detail = element("financialHistoryDetail");
      detail.replaceChildren();
      detail.classList.add("hidden");
      await loadFinancialHistory();
      setStatus("Saved calculation deleted.", "success");
    } catch (error) {
      setStatus(error?.category === "unauthorized"
        ? "Sign in again to delete this calculation."
        : "The calculation could not be deleted. Refresh history and retry.", "error");
    } finally {
      deleting = false;
    }
  }

  async function loadFinancialHistory() {
    if (loading) return;
    const list = element("financialHistoryList");
    const button = element("financialHistoryRefresh");
    if (!list || !window.UdyamAPI) return;
    loading = true;
    const requestId = ++loadSequence;
    if (button) button.disabled = true;
    list.replaceChildren();
    setStatus("Loading your financial history…", "loading");
    try {
      const response = await UdyamAPI.get("financial-history?limit=20&offset=0");
      if (requestId !== loadSequence) return;
      const data = response?.data;
      if (response?.success !== true || !Array.isArray(data?.items)) throw new Error("invalid response");
      if (!data.items.length) {
        setStatus("No saved calculations yet. Use “Save to history” after a calculation to keep it here.");
        return;
      }
      setStatus(`${data.total} saved calculation${data.total === 1 ? "" : "s"} in your account.`);
      for (const record of data.items) {
        const card = document.createElement("article");
        card.className = "bg-[#F5F7F5] border border-slate-200 rounded-xl p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3";
        const summary = document.createElement("div");
        const title = document.createElement("h3");
        title.className = "text-xs font-bold text-[#14532D]";
        title.textContent = labels[record.record_type] || "Saved calculation";
        const when = document.createElement("p");
        when.className = "text-[10px] text-slate-500 mt-1";
        const date = new Date(record.created_at);
        when.textContent = Number.isNaN(date.getTime()) ? "Date unavailable" : date.toLocaleString();
        summary.append(title, when);
        const actions = document.createElement("div");
        actions.className = "flex gap-2 shrink-0";
        const view = document.createElement("button");
        view.type = "button";
        view.className = "px-3 py-1.5 rounded-lg bg-white border border-slate-300 text-[10px] font-bold text-[#14532D]";
        view.textContent = "View details";
        view.addEventListener("click", () => void openDetail(record.id));
        const remove = document.createElement("button");
        remove.type = "button";
        remove.className = "px-3 py-1.5 rounded-lg border border-rose-200 text-[10px] font-bold text-rose-700";
        remove.textContent = "Delete";
        remove.addEventListener("click", () => void deleteRecord(record));
        actions.append(view, remove);
        card.append(summary, actions);
        list.append(card);
      }
    } catch (error) {
      if (requestId !== loadSequence) return;
      setStatus(error?.category === "unauthorized"
        ? "Sign in to view your private financial history."
        : "Financial history could not be loaded. Check the connection and retry.", "error");
    } finally {
      if (requestId === loadSequence) {
        loading = false;
        if (button) button.disabled = false;
      }
    }
  }

  window.loadFinancialHistory = loadFinancialHistory;
  window.openFinancialHistoryRecord = openDetail;
  element("financialHistoryRefresh")?.addEventListener("click", () => void loadFinancialHistory());
  window.addEventListener?.("udyam:auth-changed", () => {
    loadSequence += 1;
    detailSequence += 1;
    loading = false;
    const list = element("financialHistoryList");
    const detail = element("financialHistoryDetail");
    list?.replaceChildren();
    detail?.replaceChildren();
    detail?.classList.add("hidden");
    void loadFinancialHistory();
  });
})();
