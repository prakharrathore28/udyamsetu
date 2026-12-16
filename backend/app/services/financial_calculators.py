from decimal import Decimal, ROUND_CEILING, ROUND_HALF_UP, localcontext

from app.schemas.business import (
    BreakEvenCalculatorRequest,
    EmiCalculatorRequest,
    InvestmentCalculatorRequest,
    ProfitCalculatorRequest,
)

CENT = Decimal("0.01")


def money(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def calculate_startup_investment(request: InvestmentCalculatorRequest) -> dict[str, Decimal]:
    parts = {
        "equipment_cost": request.equipment_cost,
        "setup_cost": request.setup_cost,
        "initial_inventory": request.initial_inventory,
        "license_and_registration_cost": request.license_and_registration_cost,
        "working_capital": request.working_capital,
    }
    return {**{name: money(value) for name, value in parts.items()}, "total_estimated_investment": money(sum(parts.values(), Decimal(0)))}


def calculate_monthly_profit(request: ProfitCalculatorRequest) -> dict[str, Decimal]:
    expenses = {
        "raw_material_expenses": request.raw_material_expenses,
        "rent": request.rent,
        "electricity": request.electricity,
        "salaries": request.salaries,
        "transportation": request.transportation,
        "other_expenses": request.other_expenses,
    }
    total_expenses = sum(expenses.values(), Decimal(0))
    return {
        "monthly_revenue": money(request.monthly_revenue),
        **{name: money(value) for name, value in expenses.items()},
        "total_monthly_expenses": money(total_expenses),
        "estimated_net_monthly_profit": money(request.monthly_revenue - total_expenses),
    }


def calculate_emi(request: EmiCalculatorRequest) -> dict[str, Decimal]:
    principal = request.loan_principal
    months = request.loan_duration_months
    monthly_rate = request.annual_interest_rate / Decimal(1200)
    with localcontext() as context:
        context.prec = 32
        if monthly_rate == 0:
            exact_emi = principal / Decimal(months)
        else:
            factor = (Decimal(1) + monthly_rate) ** months
            exact_emi = principal * monthly_rate * factor / (factor - Decimal(1))
        total_repayment = exact_emi * Decimal(months)
    rounded_total = money(total_repayment)
    return {
        "monthly_emi": money(exact_emi),
        "total_repayment": rounded_total,
        "total_interest": money(rounded_total - principal),
    }


def calculate_break_even(request: BreakEvenCalculatorRequest) -> dict[str, Decimal | int]:
    contribution = request.selling_price_per_unit - request.variable_cost_per_unit
    if contribution <= 0:
        raise ValueError("Selling price must exceed variable cost per unit")
    exact_units = request.fixed_monthly_costs / contribution
    whole_units = int(exact_units.to_integral_value(rounding=ROUND_CEILING))
    return {
        "contribution_per_unit": money(contribution),
        "exact_break_even_units": exact_units.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP),
        "break_even_units": whole_units,
        "break_even_revenue": money(exact_units * request.selling_price_per_unit),
        "revenue_at_whole_unit_break_even": money(Decimal(whole_units) * request.selling_price_per_unit),
    }
