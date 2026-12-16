(function () {
  "use strict";

  const state = {
    sequence: { investment: 0, profit: 0, emi: 0, "break-even": 0 },
    pending: {},
    cache: {},
    results: {},
    payloads: {},
    saving: {},
    timer: null,
  };
  const moneyFormatter = new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    minimumFractionDigits: 0,
    maximumFractionDigits: 2,
  });

  const investmentFields = [
    ["equipment_cost", "inpEquipmentCost"],
    ["setup_cost", "inpSetupCost"],
    ["initial_inventory", "inpInitialInventory"],
    ["license_and_registration_cost", "inpLicenseCost"],
    ["working_capital", "inpWorkingCapital"],
  ];
  const profitFields = [
    ["raw_material_expenses", "inpRawMaterialExpenses"],
    ["rent", "inpRent"],
    ["electricity", "inpElectricity"],
    ["salaries", "inpSalaries"],
    ["transportation", "inpTransportation"],
    ["other_expenses", "inpOtherExpenses"],
  ];

  function byId(id) {
    return document.getElementById(id);
  }

  function formatINR(value) {
    return Number.isFinite(Number(value)) ? moneyFormatter.format(Number(value)) : "—";
  }

  function setText(id, value) {
    const element = byId(id);
    if (element) element.textContent = value;
  }

  function setEstimateNotice(id, data) {
    const element = byId(id);
    if (!element) return;
    element.textContent = typeof data.estimate_notice === "string" && data.estimate_notice.trim()
      ? data.estimate_notice
      : "Estimate notice unavailable from the backend.";
    element.hidden = false;
  }

  function clearEstimateNotice(id) {
    const element = byId(id);
    if (!element) return;
    element.textContent = "";
    element.hidden = true;
  }

  function setStatus(key, message, kind) {
    const status = byId(key === "break-even" ? "breakEvenStatus" : `${key}Status`);
    const retry = byId(key === "break-even" ? "breakEvenRetry" : `${key}Retry`);
    if (status) {
      status.textContent = message;
      status.className = kind === "error" || kind === "validation"
        ? "text-[10px] text-rose-700 mt-2"
        : kind === "loading"
          ? "text-[10px] text-[#14532D] mt-2"
          : "text-[10px] text-slate-500 mt-2";
      status.setAttribute("aria-busy", kind === "loading" ? "true" : "false");
    }
    if (retry) retry.hidden = kind !== "error";
  }

  function readFields(fields, required = []) {
    const values = {};
    let missing = false;
    for (const [name, id] of fields) {
      const element = byId(id);
      const raw = element ? element.value.trim() : "";
      if (raw === "") {
        if (required.includes(name)) missing = true;
        values[name] = null;
        continue;
      }
      if (!/^\d{1,12}(?:\.\d{1,2})?$/.test(raw)) {
        return { values, error: "Enter amounts with no more than two decimal places." };
      }
      const value = Number(raw);
      if (!Number.isFinite(value) || value < 0) {
        return { values, error: "Enter valid amounts of zero or more." };
      }
      values[name] = value;
    }
    return { values, missing, error: null };
  }

  function clearResult(key) {
    const saveButton = byId(historyButtonId(key));
    if (saveButton) {
      saveButton.hidden = true;
      saveButton.disabled = false;
      saveButton.textContent = "Save to history";
    }
    state.payloads[key] = null;
    if (key === "investment") {
      setText("lblCapEx", "—");
      setText("outInvestmentBreakdown", "");
      clearEstimateNotice("investmentEstimateNotice");
      setText("outLoan", "—");
      const total = byId("inpCapEx");
      if (total) total.value = "0";
    } else if (key === "profit") {
      setText("outMonthlyExpenses", "—");
      setText("outProfit", "—");
      setText("outMargin", "Operating margin: —");
      clearEstimateNotice("profitEstimateNotice");
      setText("txtRevBar", "—");
      setText("txtOpExBar", "—");
      setText("txtProfitBar", "—");
      const legacyExpense = byId("inpOpEx");
      if (legacyExpense) legacyExpense.value = "0";
    } else if (key === "emi") {
      setText("outEMI", "—");
      setText("outTotalRepayment", "—");
      setText("outTotalInterest", "—");
      setText("txtEMIBar", "—");
      clearEstimateNotice("emiEstimateNotice");
    } else if (key === "break-even") {
      setText("outBreakEven", "—");
      setText("outBreakEvenRevenue", "Break-even revenue: —");
      setText("outBreakEvenWholeRevenue", "Whole-unit revenue: —");
      clearEstimateNotice("breakEvenEstimateNotice");
    }
    if (key === "investment" || key === "profit") updatePayback();
    updateBars();
  }

  function historyButtonId(key) {
    return key === "break-even" ? "breakEvenSaveHistory" : `${key}SaveHistory`;
  }

  function invalidate(key, message, kind = "info") {
    state.sequence[key] += 1;
    state.pending[key] = null;
    state.results[key] = null;
    clearResult(key);
    setStatus(key, message, kind);
  }

  function responseData(key, data) {
    const required = {
      investment: ["equipment_cost", "setup_cost", "initial_inventory", "license_and_registration_cost", "working_capital", "total_estimated_investment"],
      profit: ["monthly_revenue", "raw_material_expenses", "rent", "electricity", "salaries", "transportation", "other_expenses", "total_monthly_expenses", "estimated_net_monthly_profit"],
      emi: ["monthly_emi", "total_repayment", "total_interest"],
      "break-even": ["break_even_units", "break_even_revenue", "revenue_at_whole_unit_break_even"],
    }[key];
    if (!data || required.some(field =>
      data[field] === null || data[field] === undefined || data[field] === "" || !Number.isFinite(Number(data[field]))
    )) {
      throw new Error("Invalid calculator response");
    }
    return data;
  }

  function safeFailureMessage(error) {
    if (error?.status === 422 || error?.category === "validation") {
      return "The backend rejected these values. Review the inputs and retry.";
    }
    return "The calculator could not reach or complete the backend request. Check the connection and retry.";
  }

  function calculate(key, endpoint, payload, force = false) {
    const signature = JSON.stringify(payload);
    const cached = state.cache[key];
    if (!force && cached?.signature === signature) {
      state.results[key] = cached.data;
      state.payloads[key] = { ...payload };
      renderResult(key, cached.data);
      const button = byId(historyButtonId(key));
      if (button) button.hidden = false;
      setStatus(key, "Result returned by the backend.", "success");
      return Promise.resolve(cached.data);
    }
    const pending = state.pending[key];
    if (!force && pending?.signature === signature) return pending.promise;

    const requestId = ++state.sequence[key];
    clearResult(key);
    setStatus(key, "⟳ Calculating with the backend…", "loading");
    const promise = UdyamAPI.post(endpoint, payload)
      .then(envelope => {
        if (envelope?.success !== true) throw new Error("Unsuccessful calculator response");
        const data = responseData(key, envelope.data);
        if (requestId !== state.sequence[key]) return null;
        state.cache[key] = { signature, data };
        state.results[key] = data;
        state.payloads[key] = { ...payload };
        renderResult(key, data);
        const button = byId(historyButtonId(key));
        if (button) button.hidden = false;
        setStatus(key, "Result returned by the backend.", "success");
        return data;
      })
      .catch(error => {
        if (requestId !== state.sequence[key]) return null;
        state.cache[key] = null;
        state.results[key] = null;
        clearResult(key);
        setStatus(key, safeFailureMessage(error), "error");
        return null;
      })
      .finally(() => {
        if (requestId === state.sequence[key]) state.pending[key] = null;
      });
    state.pending[key] = { signature, promise };
    return promise;
  }

  function renderResult(key, data) {
    if (key === "investment") {
      const total = Number(data.total_estimated_investment);
      setText("lblCapEx", formatINR(total));
      const legacyTotal = byId("inpCapEx");
      if (legacyTotal) legacyTotal.value = String(total);
      const equity = Number(byId("inpEquity")?.value || 0);
      setText("outLoan", formatINR(Math.max(0, total - equity)));
      setText("outInvestmentBreakdown", [
        `Equipment ${formatINR(data.equipment_cost)}`,
        `Setup ${formatINR(data.setup_cost)}`,
        `Inventory ${formatINR(data.initial_inventory)}`,
        `License ${formatINR(data.license_and_registration_cost)}`,
        `Working capital ${formatINR(data.working_capital)}`,
      ].join(" · "));
      setEstimateNotice("investmentEstimateNotice", data);
      updatePayback();
    } else if (key === "profit") {
      const totalExpenses = Number(data.total_monthly_expenses);
      const revenue = Number(data.monthly_revenue);
      const operatingProfit = Number(data.estimated_net_monthly_profit);
      setText("outMonthlyExpenses", formatINR(totalExpenses));
      setText("outProfit", formatINR(operatingProfit));
      setText("outMargin", revenue > 0
        ? `Operating margin: ${((operatingProfit / revenue) * 100).toFixed(1)}% (profit ÷ revenue)`
        : "Operating margin: unavailable when revenue is zero");
      setText("txtRevBar", formatINR(revenue));
      setText("txtOpExBar", formatINR(totalExpenses));
      setText("txtProfitBar", formatINR(operatingProfit));
      setEstimateNotice("profitEstimateNotice", data);
      const legacyExpense = byId("inpOpEx");
      if (legacyExpense) legacyExpense.value = String(totalExpenses);
      updatePayback();
    } else if (key === "emi") {
      setText("outEMI", formatINR(data.monthly_emi));
      setText("outTotalRepayment", formatINR(data.total_repayment));
      setText("outTotalInterest", formatINR(data.total_interest));
      setText("txtEMIBar", formatINR(data.monthly_emi));
      setEstimateNotice("emiEstimateNotice", data);
    } else if (key === "break-even") {
      setText("outBreakEven", `${Number(data.break_even_units).toLocaleString("en-IN")} units`);
      setText("outBreakEvenRevenue", `Break-even revenue: ${formatINR(data.break_even_revenue)}`);
      setText("outBreakEvenWholeRevenue", `Revenue at whole-unit target: ${formatINR(data.revenue_at_whole_unit_break_even)}`);
      setEstimateNotice("breakEvenEstimateNotice", data);
    }
    updateBars();
  }

  function updatePayback() {
    const investment = state.results.investment?.total_estimated_investment;
    const profit = state.results.profit?.estimated_net_monthly_profit;
    if (!Number.isFinite(Number(investment)) || !Number.isFinite(Number(profit))) {
      setText("outPayback", "Investment payback: —");
      return;
    }
    if (Number(profit) <= 0) {
      setText("outPayback", "Simple investment payback: not reached at current operating profit");
      return;
    }
    const months = Number(investment) === 0 ? 0 : Math.ceil(Number(investment) / Number(profit));
    setText("outPayback", `Simple investment payback: ${months} months (separate from break-even sales)`);
  }

  function updateBars() {
    const result = state.results.profit;
    if (!result) {
      ["barOpExWidth", "barEMIWidth", "barProfitWidth"].forEach(id => {
        const bar = byId(id);
        if (bar) window.setMeterWidth?.(bar, 0);
      });
      return;
    }
    const revenue = Number(result.monthly_revenue);
    const expenses = Number(result.total_monthly_expenses);
    const profit = Number(result.estimated_net_monthly_profit);
    if (revenue <= 0) return;
    const opexBar = byId("barOpExWidth");
    const emiBar = byId("barEMIWidth");
    const profitBar = byId("barProfitWidth");
    if (opexBar) window.setMeterWidth?.(opexBar, Math.max(0, Math.min(100, (expenses / revenue) * 100)));
    const emi = state.results.emi ? Number(state.results.emi.monthly_emi) : 0;
    if (emiBar) window.setMeterWidth?.(emiBar, Math.max(0, Math.min(100, (emi / revenue) * 100)));
    if (profitBar) window.setMeterWidth?.(profitBar, Math.max(0, Math.min(100, (profit / revenue) * 100)));
  }

  function investmentPayload() {
    const parsed = readFields(investmentFields, investmentFields.map(([name]) => name));
    if (parsed.error) return { error: parsed.error };
    if (parsed.missing) return { incomplete: true };
    return { payload: parsed.values };
  }

  function profitPayload() {
    const parsed = readFields([
      ["monthly_revenue", "inpRevenue"],
      ...profitFields,
    ], ["monthly_revenue", ...profitFields.map(([name]) => name)]);
    if (parsed.error) return { error: parsed.error };
    if (parsed.missing) return { incomplete: true };
    return { payload: parsed.values };
  }

  function breakEvenPayload() {
    const fields = [
      ["fixed_monthly_costs", "inpFixedMonthlyCosts"],
      ["variable_cost_per_unit", "inpVariableCostPerUnit"],
      ["selling_price_per_unit", "inpSellingPricePerUnit"],
    ];
    const parsed = readFields(fields, fields.map(([name]) => name));
    if (parsed.error) return { error: parsed.error };
    if (parsed.missing) return { incomplete: true };
    if (parsed.values.selling_price_per_unit <= 0 || parsed.values.selling_price_per_unit <= parsed.values.variable_cost_per_unit) {
      return { error: "Selling price per unit must be greater than variable cost per unit." };
    }
    return { payload: parsed.values };
  }

  async function runInvestment(force = false) {
    const parsed = investmentPayload();
    if (parsed.error || parsed.incomplete) {
      invalidate("investment", parsed.error || "Enter all five amounts to calculate.", parsed.error ? "validation" : "info");
      invalidate("emi", "Complete the investment breakdown to calculate EMI.");
      return null;
    }
    invalidate("emi", "Updating the loan amount from the investment breakdown…");
    const data = await calculate("investment", "calculators/investment", parsed.payload, force);
    if (data) await runEmi(Number(data.total_estimated_investment), force);
    else invalidate("emi", "Complete or retry the investment calculation before EMI.");
    return data;
  }

  function runProfit(force = false) {
    const parsed = profitPayload();
    if (parsed.error || parsed.incomplete) {
      invalidate("profit", parsed.error || "Enter monthly revenue and all six expense amounts to calculate.", parsed.error ? "validation" : "info");
      return Promise.resolve(null);
    }
    return calculate("profit", "calculators/profit", parsed.payload, force);
  }

  function runBreakEven(force = false) {
    const parsed = breakEvenPayload();
    if (parsed.error || parsed.incomplete) {
      invalidate("break-even", parsed.error || "Enter fixed costs and both per-unit amounts to calculate.", parsed.error ? "validation" : "info");
      return Promise.resolve(null);
    }
    return calculate("break-even", "calculators/break-even", parsed.payload, force);
  }

  async function runEmi(totalInvestment, force = false) {
    const equity = Number(byId("inpEquity")?.value || 0);
    const principal = totalInvestment - equity;
    if (!Number.isFinite(principal) || principal <= 0) {
      invalidate("emi", "Available promoter equity covers the investment; no loan EMI is needed.");
      return null;
    }
    const rateInput = byId("inpInterestRate");
    const rateRaw = rateInput ? rateInput.value.trim() : "";
    const rate = Number(rateRaw);
    const years = Number(byId("inpTenure")?.value);
    const months = years * 12;
    if (!/^\d{1,3}(?:\.\d{1,4})?$/.test(rateRaw) || !Number.isFinite(rate) || rate < 0 || rate > 100 || !Number.isInteger(months) || months < 1 || months > 600) {
      invalidate("emi", "Enter a valid annual interest rate (0–100%) and loan tenure.", "validation");
      return null;
    }
    return calculate("emi", "calculators/emi", {
      loan_principal: Number(principal.toFixed(2)),
      annual_interest_rate: rate,
      loan_duration_months: months,
    }, force);
  }

  function runFinancialModel() {
    const equityInput = byId("inpEquity");
    const equityAmount = equityInput ? Number(equityInput.value) : NaN;
    if (Number.isFinite(equityAmount)) setText("lblEquity", formatINR(equityAmount));
    clearTimeout(state.timer);
    state.timer = setTimeout(() => {
      runProfit();
      runBreakEven();
      runInvestment();
    }, 250);
  }

  function retryFinancialCalculator(key) {
    clearTimeout(state.timer);
    if (key === "investment") return runInvestment(true);
    if (key === "profit") return runProfit(true);
    if (key === "break-even") return runBreakEven(true);
    if (key === "emi") {
      const investment = state.results.investment?.total_estimated_investment;
      if (Number.isFinite(Number(investment))) return runEmi(Number(investment), true);
      setStatus("emi", "Complete or retry the investment calculation before EMI.", "info");
    }
  }

  async function saveFinancialCalculation(key) {
    const payload = state.payloads[key];
    const button = byId(historyButtonId(key));
    const statusId = key === "break-even" ? "breakEvenStatus" : `${key}Status`;
    const endpoint = key === "break-even" ? "calculators/break-even" : `calculators/${key}`;
    if (!payload || state.saving[key]) return;
    state.saving[key] = true;
    if (button) {
      button.disabled = true;
      button.textContent = "Saving…";
    }
    setText(statusId, "Saving this calculation to your account history…");
    try {
      const response = await UdyamAPI.post(endpoint, { ...payload, save_history: true });
      if (response?.success !== true) throw new Error("Unsuccessful save response");
      window.dispatchEvent?.(new Event("udyam:financial-history-changed"));
      if (button) button.textContent = "Saved to history";
      setText(statusId, "Saved to your financial history.");
      if (typeof window.loadFinancialHistory === "function") await window.loadFinancialHistory();
    } catch (error) {
      if (button) {
        button.disabled = false;
        button.textContent = "Save to history";
      }
      setText(statusId, error?.category === "unauthorized"
        ? "Sign in to save this calculation to your financial history."
        : "This calculation could not be saved. Check the connection and retry.");
    } finally {
      state.saving[key] = false;
    }
  }

  function loadIntoPlanner(name, category, capex, opex, revenue) {
    const businessName = byId("inpBizName");
    if (businessName) businessName.value = name || "";
    const categorySelect = byId("inpBizCat");
    if (categorySelect && [...categorySelect.options].some(option => option.value === category)) {
      categorySelect.value = category;
    }
    const revenueInput = byId("inpRevenue");
    revenueInput.value = revenue !== null && revenue !== undefined && revenue !== "" && Number.isFinite(Number(revenue))
      ? String(revenue)
      : "";

    for (const [, id] of investmentFields) byId(id).value = "";
    for (const [, id] of profitFields) byId(id).value = "";
    ["inpFixedMonthlyCosts", "inpVariableCostPerUnit", "inpSellingPricePerUnit"].forEach(id => { byId(id).value = ""; });
    byId("inpCapEx").value = "0";
    byId("inpOpEx").value = "0";
    const note = byId("plannerCatalogReference");
    if (note) {
      const hasInvestmentEstimate = capex !== null && capex !== undefined && capex !== "" && Number.isFinite(Number(capex));
      const hasExpenseEstimate = opex !== null && opex !== undefined && opex !== "" && Number.isFinite(Number(opex));
      const investmentText = hasInvestmentEstimate ? formatINR(capex) : "not provided";
      const expenseText = hasExpenseEstimate ? formatINR(opex) : "not provided";
      note.textContent = `Catalog reference estimates: investment ${investmentText}; monthly expenses ${expenseText}. These are totals without component breakdowns and are not submitted as calculator inputs. Enter the breakdowns below.`;
      note.hidden = false;
    }
    if (typeof window.switchView === "function") window.switchView("planner");
    runFinancialModel();
  }

  window.runFinancialModel = runFinancialModel;
  window.retryFinancialCalculator = retryFinancialCalculator;
  window.saveFinancialCalculation = saveFinancialCalculation;
  window.loadIntoPlanner = loadIntoPlanner;
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", runFinancialModel, { once: true });
  } else {
    runFinancialModel();
  }
})();
