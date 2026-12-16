from datetime import date, datetime
from decimal import Decimal
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.schemas.common import APIResponse

Money = Annotated[Decimal, Field(ge=0, max_digits=14, decimal_places=2)]
ESTIMATE_NOTICE = "Indicative INR estimates only; actual costs, revenue, and profit vary and are not guaranteed."
ESTIMATE_BASIS = "These ranges come from the seeded business catalog. The catalog does not record a source, sample geography, or estimation method; they are not verified local results."
MARKET_EVIDENCE_UNAVAILABLE = "No source-attributed village or district market evidence is available for this idea and location. Local population, demand, and competitor conditions have not been verified."


class BusinessCategoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    slug: str
    name: str
    description: str


class BusinessIdeaRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    slug: str
    name: str
    category: BusinessCategoryRead
    description: str
    target_customer: str
    required_skills: list[str]
    difficulty_level: str
    rural_suitability: bool
    urban_suitability: bool
    minimum_investment: float
    maximum_investment: float
    equipment_requirements: list[str]
    raw_material_requirements: list[str]
    expected_monthly_revenue_min: float
    expected_monthly_revenue_max: float
    expected_monthly_expenses_min: float
    expected_monthly_expenses_max: float
    expected_monthly_profit_min: float
    expected_monthly_profit_max: float
    required_space_sqm: float | None
    workers_min: int
    workers_max: int
    risk_level: str
    scalability: str
    seasonal_dependency: bool
    financial_estimate_notice: str = ESTIMATE_NOTICE
    financial_estimate_basis: str = ESTIMATE_BASIS
    financial_estimates_verified: bool = False


class BusinessIdeaPage(BaseModel):
    items: list[BusinessIdeaRead]
    total: int
    limit: int
    offset: int


class CalculatorRequest(BaseModel):
    """Calculator persistence is opt-in; ordinary calculations remain transient."""

    save_history: bool = False


class InvestmentCalculatorRequest(CalculatorRequest):
    equipment_cost: Money = Decimal("0")
    setup_cost: Money = Decimal("0")
    initial_inventory: Money = Decimal("0")
    license_and_registration_cost: Money = Decimal("0")
    working_capital: Money = Decimal("0")
    business_idea_id: UUID | None = None


class InvestmentCalculatorResult(BaseModel):
    equipment_cost: float
    setup_cost: float
    initial_inventory: float
    license_and_registration_cost: float
    working_capital: float
    total_estimated_investment: float
    currency: Literal["INR"] = "INR"
    estimate_notice: str = ESTIMATE_NOTICE


class ProfitCalculatorRequest(CalculatorRequest):
    monthly_revenue: Money
    raw_material_expenses: Money = Decimal("0")
    rent: Money = Decimal("0")
    electricity: Money = Decimal("0")
    salaries: Money = Decimal("0")
    transportation: Money = Decimal("0")
    other_expenses: Money = Decimal("0")
    business_idea_id: UUID | None = None


class ProfitCalculatorResult(BaseModel):
    monthly_revenue: float
    raw_material_expenses: float
    rent: float
    electricity: float
    salaries: float
    transportation: float
    other_expenses: float
    total_monthly_expenses: float
    estimated_net_monthly_profit: float
    currency: Literal["INR"] = "INR"
    estimate_notice: str = ESTIMATE_NOTICE


class EmiCalculatorRequest(CalculatorRequest):
    loan_principal: Annotated[Decimal, Field(gt=0, max_digits=14, decimal_places=2)]
    annual_interest_rate: Annotated[Decimal, Field(ge=0, le=100, max_digits=7, decimal_places=4)]
    loan_duration_months: Annotated[int, Field(ge=1, le=600)]
    business_idea_id: UUID | None = None


class EmiCalculatorResult(BaseModel):
    monthly_emi: float
    total_repayment: float
    total_interest: float
    currency: Literal["INR"] = "INR"
    estimate_notice: str = ESTIMATE_NOTICE


class BreakEvenCalculatorRequest(CalculatorRequest):
    fixed_monthly_costs: Money
    variable_cost_per_unit: Money
    selling_price_per_unit: Annotated[Decimal, Field(gt=0, max_digits=14, decimal_places=2)]
    business_idea_id: UUID | None = None

    @model_validator(mode="after")
    def require_positive_contribution(self) -> "BreakEvenCalculatorRequest":
        if self.selling_price_per_unit <= self.variable_cost_per_unit:
            raise ValueError("Selling price must exceed variable cost per unit")
        return self


class BreakEvenCalculatorResult(BaseModel):
    contribution_per_unit: float
    exact_break_even_units: float
    break_even_units: int
    break_even_revenue: float
    revenue_at_whole_unit_break_even: float
    currency: Literal["INR"] = "INR"
    estimate_notice: str = ESTIMATE_NOTICE


class MarketEvidenceRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    geography_level: Literal["state", "district", "subdistrict", "village"]
    geography_name: str
    state: str
    district: str | None
    subdistrict: str | None
    village: str | None
    category_slug: str | None
    evidence_type: Literal["population", "competitor_count", "demand_indicator", "price_observation"]
    value: float | None
    unit: str
    source_name: str
    source_url: str
    source_reference_date: date | None
    collected_at: datetime
    verified_at: date | None
    verification_status: Literal["verified", "unverified"]
    methodology: str


class BusinessAssessmentRequest(BaseModel):
    investment_budget: Money
    environment: Literal["rural", "semi_urban", "urban"] = "rural"
    state: str | None = Field(default=None, min_length=2, max_length=100)
    district: str | None = Field(default=None, min_length=2, max_length=120)
    village: str | None = Field(default=None, min_length=2, max_length=160)
    available_space_sqm: Money | None = None
    skills: list[str] = Field(default_factory=list, max_length=30)
    interests: list[str] = Field(default_factory=list, max_length=30)
    risk_tolerance: Literal["low", "medium", "high"] = "medium"

    @field_validator("skills", "interests")
    @classmethod
    def normalize_terms(cls, values: list[str]) -> list[str]:
        return list(dict.fromkeys(term.strip().lower() for term in values if term.strip()))


class FeasibilityRequest(BusinessAssessmentRequest):
    business_idea_id: UUID


class FeasibilityResult(BaseModel):
    business_idea: BusinessIdeaRead
    feasibility_score: int
    feasibility_category: Literal[
        "Highly Suitable", "Suitable", "Potentially Suitable", "Not Recommended"
    ]
    score_breakdown: dict[str, int]
    strengths: list[str]
    risks: list[str]
    missing_requirements: list[str]
    recommendation_explanation: str
    evidence_assumptions: list[str] = Field(default_factory=list)
    market_evidence_status: Literal["available", "unavailable"] = "unavailable"
    market_evidence_notice: str = MARKET_EVIDENCE_UNAVAILABLE
    market_evidence: list[MarketEvidenceRead] = Field(default_factory=list)
    estimate_notice: str = ESTIMATE_NOTICE


class RecommendationsRequest(BusinessAssessmentRequest):
    limit: Annotated[int, Field(ge=1, le=20)] = 10


class BusinessRecommendation(BaseModel):
    business: BusinessIdeaRead
    recommendation_score: int
    score_breakdown: dict[str, int]
    suitability_explanation: str
    advantages: list[str]
    disadvantages: list[str]
    required_skills: list[str]
    missing_requirements: list[str]
    evidence_assumptions: list[str] = Field(default_factory=list)
    market_evidence_status: Literal["available", "unavailable"] = "unavailable"
    market_evidence_notice: str = MARKET_EVIDENCE_UNAVAILABLE
    market_evidence: list[MarketEvidenceRead] = Field(default_factory=list)


class RecommendationsResult(BaseModel):
    scoring_method: Literal["Deterministic, explainable rule-based score; not an AI prediction"] = (
        "Deterministic, explainable rule-based score; not an AI prediction"
    )
    weights: dict[str, int]
    items: list[BusinessRecommendation]
    estimate_notice: str = ESTIMATE_NOTICE


class SaveBusinessRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    business_id: UUID


class SavedBusinessRead(BaseModel):
    created_at: datetime
    business: BusinessIdeaRead


class SavedBusinessList(BaseModel):
    items: list[SavedBusinessRead]


class MarketEvidenceList(BaseModel):
    status: Literal["available", "unavailable"]
    records: list[MarketEvidenceRead]
    message: str


BusinessIdeaEnvelope = APIResponse[BusinessIdeaRead]
BusinessIdeaPageEnvelope = APIResponse[BusinessIdeaPage]
BusinessCategoryListEnvelope = APIResponse[list[BusinessCategoryRead]]
FeasibilityEnvelope = APIResponse[FeasibilityResult]
RecommendationsEnvelope = APIResponse[RecommendationsResult]
SavedBusinessListEnvelope = APIResponse[SavedBusinessList]
MarketEvidenceEnvelope = APIResponse[MarketEvidenceList]
