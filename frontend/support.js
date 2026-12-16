(function () {
  "use strict";

  let submitting = false;
  let loading = false;
  let adminChecked = false;
  const statusLabels = {
    open: "Open", in_progress: "In Progress", waiting_for_user: "Waiting for User",
    resolved: "Resolved", closed: "Closed",
  };
  const priorityLabels = { low: "Low", medium: "Medium", high: "High" };
  const categoryLabels = {
    account_login: "Account and Login", business_recommendations: "Business Recommendations",
    government_schemes: "Government Schemes", financial_planner: "Financial Planner",
    technical_problems: "Technical Problems", other: "Other",
  };
  const byId = id => document.getElementById(id);

  function message(id, value, kind = "info") {
    const target = byId(id);
    if (!target) return;
    target.textContent = value;
    target.className = `text-xs ${kind === "error" ? "text-rose-700" : kind === "success" ? "text-emerald-700" : "text-slate-600"}`;
    target.setAttribute("aria-busy", kind === "loading" ? "true" : "false");
  }

  function button(text, className, action) {
    const element = document.createElement("button");
    element.type = "button";
    element.className = className;
    element.textContent = text;
    element.addEventListener("click", action);
    return element;
  }

  function showTicketDetail(ticket, host = byId("supportTicketDetail")) {
    host.replaceChildren();
    host.classList.remove("hidden");
    const heading = document.createElement("h4");
    heading.className = "text-sm font-bold text-[#14532D]";
    heading.textContent = `${ticket.reference_number} · ${ticket.subject}`;
    const overview = document.createElement("p");
    overview.className = "mt-1 text-xs text-slate-600";
    const created = new Date(ticket.created_at);
    const updated = new Date(ticket.updated_at);
    overview.textContent = `${categoryLabels[ticket.category] || ticket.category} · ${statusLabels[ticket.status] || ticket.status} · ${priorityLabels[ticket.priority] || ticket.priority} · Created ${Number.isNaN(created.getTime()) ? "date unavailable" : created.toLocaleString()} · Updated ${Number.isNaN(updated.getTime()) ? "date unavailable" : updated.toLocaleString()}`;
    const description = document.createElement("p");
    description.className = "mt-3 whitespace-pre-wrap break-words rounded-xl bg-[#F5F7F5] p-3 text-xs text-slate-700";
    description.textContent = ticket.description;
    host.append(heading, overview, description);
    const activityHeading = document.createElement("h5");
    activityHeading.className = "mt-4 text-xs font-bold text-[#14532D]";
    activityHeading.textContent = "Ticket history and responses";
    host.append(activityHeading);
    const activities = document.createElement("div");
    activities.className = "mt-2 space-y-2";
    for (const entry of ticket.activities || []) {
      if (entry.event_type === "created") continue;
      const row = document.createElement("div");
      row.className = "rounded-xl border border-slate-200 p-3 text-xs";
      const line = document.createElement("p");
      line.className = "font-semibold text-slate-700";
      const date = new Date(entry.created_at);
      const when = Number.isNaN(date.getTime()) ? "Date unavailable" : date.toLocaleString();
      const action = entry.event_type === "response" ? `${entry.actor_type === "admin" ? "Support response" : "Your response"}`
        : entry.event_type === "status_changed" ? `Status: ${statusLabels[entry.from_status] || entry.from_status} → ${statusLabels[entry.to_status] || entry.to_status}`
          : `Priority: ${priorityLabels[entry.from_priority] || entry.from_priority} → ${priorityLabels[entry.to_priority] || entry.to_priority}`;
      line.textContent = `${action} · ${when}`;
      row.append(line);
      if (entry.message) {
        const body = document.createElement("p");
        body.className = "mt-1 whitespace-pre-wrap break-words text-slate-600";
        body.textContent = entry.message;
        row.append(body);
      }
      activities.append(row);
    }
    if (!activities.children.length) {
      const empty = document.createElement("p");
      empty.className = "text-xs text-slate-500";
      empty.textContent = "No support responses or updates yet.";
      activities.append(empty);
    }
    host.append(activities);
  }

  async function loadMyTickets() {
    if (loading || !window.UdyamAPI) return;
    const list = byId("supportTicketList");
    const detail = byId("supportTicketDetail");
    if (!list) return;
    loading = true;
    list.replaceChildren();
    message("supportListStatus", "Loading your support tickets…", "loading");
    const search = byId("supportTicketSearch")?.value.trim();
    const query = new URLSearchParams({ limit: "50", offset: "0" });
    if (search) query.set("reference", search);
    try {
      const response = await UdyamAPI.get(`support/tickets?${query.toString()}`);
      if (response?.success !== true || !Array.isArray(response.data?.items)) throw new Error("Invalid ticket list response");
      if (!response.data.items.length) {
        message("supportListStatus", search ? "No ticket matched that reference." : "You have not submitted any support tickets yet.");
        return;
      }
      message("supportListStatus", `${response.data.total} ticket${response.data.total === 1 ? "" : "s"} found.`);
      for (const ticket of response.data.items) {
        const row = document.createElement("article");
        row.className = "flex flex-col sm:flex-row sm:items-center justify-between gap-3 rounded-xl border border-slate-200 bg-[#F5F7F5] p-4";
        const summary = document.createElement("div");
        const title = document.createElement("h4");
        title.className = "text-xs font-bold text-[#14532D]";
        title.textContent = `${ticket.reference_number} · ${ticket.subject}`;
        const line = document.createElement("p");
        line.className = "mt-1 text-[10px] text-slate-600";
        const updated = new Date(ticket.updated_at);
        line.textContent = `${categoryLabels[ticket.category] || ticket.category} · ${statusLabels[ticket.status] || ticket.status} · Updated ${Number.isNaN(updated.getTime()) ? "date unavailable" : updated.toLocaleString()}`;
        summary.append(title, line);
        row.append(summary, button("View details", "rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-[10px] font-bold text-[#14532D]", async () => {
          detail.classList.remove("hidden");
          detail.textContent = "Loading ticket details…";
          try {
            const result = await UdyamAPI.get(`support/tickets/${encodeURIComponent(ticket.reference_number)}`);
            if (result?.success !== true || !result.data) throw new Error("Invalid ticket detail response");
            showTicketDetail(result.data, detail);
          } catch (error) {
            detail.replaceChildren();
            detail.classList.remove("hidden");
            const failure = document.createElement("p");
            failure.className = "text-xs text-rose-700";
            failure.textContent = error?.category === "unauthorized" ? "Sign in to view this ticket." : "Ticket details could not be loaded. Retry.";
            detail.append(failure);
          }
        }));
        list.append(row);
      }
    } catch (error) {
      message("supportListStatus", error?.category === "unauthorized"
        ? "Sign in to submit and track support tickets."
        : "Support tickets could not be loaded. Check the connection and retry.", "error");
    } finally {
      loading = false;
    }
  }

  async function submitTicket(event) {
    event.preventDefault();
    const form = byId("supportTicketForm");
    const submit = byId("supportSubmit");
    if (submitting || !form.reportValidity()) return;
    const subject = byId("supportSubject").value.trim();
    const description = byId("supportDescription").value.trim();
    if (subject.length < 3 || description.length < 10) {
      message("supportStatus", "Enter a subject (at least 3 characters) and description (at least 10 characters).", "error");
      return;
    }
    submitting = true;
    submit.disabled = true;
    message("supportStatus", "Submitting your ticket…", "loading");
    try {
      const response = await UdyamAPI.post("support/tickets", {
        subject,
        category: byId("supportCategory").value,
        priority: byId("supportPriority").value,
        description,
      });
      if (response?.success !== true || !response.data?.reference_number) throw new Error("Invalid ticket response");
      form.reset();
      message("supportStatus", `Support ticket submitted. Your reference number is ${response.data.reference_number}.`, "success");
      await loadMyTickets();
    } catch (error) {
      message("supportStatus", error?.category === "unauthorized"
        ? "Sign in to submit a support ticket."
        : error?.category === "validation"
          ? "Check the subject, category, priority, and description, then retry."
          : "The ticket could not be submitted. Check the connection and retry.", "error");
    } finally {
      submitting = false;
      submit.disabled = false;
    }
  }

  function addAdminEditor(host, ticket) {
    showTicketDetail(ticket, host);
    const form = document.createElement("form");
    form.className = "mt-3 grid grid-cols-1 sm:grid-cols-3 gap-2";
    const status = document.createElement("select");
    status.className = "rounded-lg border border-slate-300 px-2 py-2 text-xs bg-white";
    for (const [value, label] of Object.entries(statusLabels)) {
      const option = document.createElement("option"); option.value = value; option.textContent = label; option.selected = value === ticket.status; status.append(option);
    }
    const priority = document.createElement("select");
    priority.className = "rounded-lg border border-slate-300 px-2 py-2 text-xs bg-white";
    for (const [value, label] of Object.entries(priorityLabels)) {
      const option = document.createElement("option"); option.value = value; option.textContent = label; option.selected = value === ticket.priority; priority.append(option);
    }
    const response = document.createElement("textarea");
    response.maxLength = 5000; response.placeholder = "Support response (optional)"; response.rows = 2;
    response.className = "sm:col-span-3 rounded-lg border border-slate-300 px-3 py-2 text-xs";
    const submit = document.createElement("button"); submit.type = "submit"; submit.textContent = "Save ticket update";
    submit.className = "justify-self-start rounded-lg bg-[#14532D] px-3 py-2 text-xs font-bold text-white";
    const statusText = document.createElement("p"); statusText.className = "sm:col-span-2 self-center text-xs text-slate-600";
    form.append(status, priority, submit, response, statusText);
    form.addEventListener("submit", async event => {
      event.preventDefault();
      const payload = { status: status.value, priority: priority.value };
      if (response.value.trim()) payload.response = response.value.trim();
      submit.disabled = true; statusText.textContent = "Saving…";
      try {
        const result = await UdyamAPI.patch(`support/admin/tickets/${encodeURIComponent(ticket.reference_number)}`, payload);
        if (result?.success !== true || !result.data) throw new Error("Invalid admin update response");
        statusText.textContent = "Ticket updated.";
        addAdminEditor(host, result.data);
        await loadAdminTickets();
      } catch (error) {
        submit.disabled = false;
        statusText.textContent = error?.category === "forbidden" ? "Administrator access required." : "Update could not be saved. Retry.";
        statusText.className = "sm:col-span-2 self-center text-xs text-rose-700";
      }
    });
    host.append(form);
  }

  async function loadAdminTickets() {
    const panel = byId("supportAdminPanel");
    const list = byId("supportAdminTicketList");
    const query = new URLSearchParams({ limit: "50", offset: "0" });
    const search = byId("supportAdminSearch")?.value.trim();
    const status = byId("supportAdminStatusFilter")?.value;
    const category = byId("supportAdminCategoryFilter")?.value;
    const priority = byId("supportAdminPriorityFilter")?.value;
    if (search) query.set("search", search);
    if (status) query.set("status", status);
    if (category) query.set("category", category);
    if (priority) query.set("priority", priority);
    try {
      const result = await UdyamAPI.get(`support/admin/tickets?${query.toString()}`);
      if (result?.success !== true || !Array.isArray(result.data?.items)) throw new Error("Invalid admin ticket response");
      panel.classList.remove("hidden");
      list.replaceChildren();
      message("supportAdminStatus", `${result.data.total} ticket${result.data.total === 1 ? "" : "s"} found.`);
      for (const ticket of result.data.items) {
        const card = document.createElement("article"); card.className = "rounded-xl border border-slate-200 bg-white p-4";
        addAdminEditor(card, ticket); list.append(card);
      }
    } catch (error) {
      if (error?.category === "unauthorized" || error?.category === "forbidden") {
        panel.classList.add("hidden");
        return;
      }
      message("supportAdminStatus", "Administrator ticket list could not be loaded.", "error");
    }
  }

  function initialize() {
    byId("supportTicketForm")?.addEventListener("submit", submitTicket);
    byId("supportTicketRefresh")?.addEventListener("click", () => void loadMyTickets());
    byId("supportTicketSearch")?.addEventListener("keydown", event => { if (event.key === "Enter") { event.preventDefault(); void loadMyTickets(); } });
    byId("supportAdminRefresh")?.addEventListener("click", () => void loadAdminTickets());
    byId("supportAdminSearch")?.addEventListener("keydown", event => { if (event.key === "Enter") { event.preventDefault(); void loadAdminTickets(); } });
    byId("supportAdminStatusFilter")?.addEventListener("change", () => void loadAdminTickets());
    byId("supportAdminCategoryFilter")?.addEventListener("change", () => void loadAdminTickets());
    byId("supportAdminPriorityFilter")?.addEventListener("change", () => void loadAdminTickets());
    const currentSwitchView = window.switchView;
    if (typeof currentSwitchView === "function" && !currentSwitchView.__supportWrapped) {
      const wrappedSwitchView = function (view, ...rest) {
        const result = currentSwitchView.call(this, view, ...rest);
        if (view === "support") {
          void loadMyTickets();
          if (!adminChecked) { adminChecked = true; void loadAdminTickets(); }
        }
        return result;
      };
      wrappedSwitchView.__supportWrapped = true;
      window.switchView = wrappedSwitchView;
    }
    window.addEventListener?.("udyam:auth-changed", () => {
      byId("supportTicketList")?.replaceChildren();
      byId("supportTicketDetail")?.classList.add("hidden");
      adminChecked = false;
      if (document.getElementById("view-support")?.classList.contains("active")) {
        void loadMyTickets();
        adminChecked = true; void loadAdminTickets();
      } else {
        message("supportListStatus", "Sign in to view your support tickets.");
      }
    });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", initialize, { once: true });
  else initialize();
})();
