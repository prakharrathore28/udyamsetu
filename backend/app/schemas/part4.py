from datetime import date, datetime, UTC
from decimal import Decimal
from typing import Annotated, Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, computed_field, model_validator

from app.schemas.common import APIResponse

Language = Literal["en", "hi", "ur", "mr"]
SchemeStatus = Literal["verified", "requires_verification"]
Amount = Annotated[Decimal, Field(max_digits=14, decimal_places=2)]
SCHEME_REVIEW_INTERVAL_DAYS = 180


class GovernmentSchemeRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    slug: str
    name: str
    description: str
    target_beneficiaries: str
    eligibility_summary: str
    financial_assistance: str
    benefits: list[str]
    required_documents: list[str]
    document_checklist_status: str
    application_process: str
    official_source_url: str
    verification_status: SchemeStatus
    status_note: str
    last_verified_at: date

    @computed_field
    @property
    def verification_warning(self) -> str | None:
        if self.verification_status != "verified":
            return self.status_note or "This scheme record requires source verification."
        age_days = max(0, (datetime.now(UTC).date() - self.last_verified_at).days)
        if age_days > SCHEME_REVIEW_INTERVAL_DAYS:
            return (
                f"Internal review is overdue ({age_days} days since the source check; "
                f"review interval {SCHEME_REVIEW_INTERVAL_DAYS} days). Confirm current terms with the official source."
            )
        return None


class SchemeList(BaseModel):
    items: list[GovernmentSchemeRead]
    total: int


class SchemeRecommendationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    business_idea_id: UUID | None = None
    business_category: str | None = Field(default=None, min_length=2, max_length=80)
    state: str | None = Field(default=None, min_length=2, max_length=80)
    environment: Literal["rural", "semi_urban", "urban"] | None = None
    project_cost: Annotated[Decimal, Field(gt=0, max_digits=14, decimal_places=2)] | None = None
    loan_amount: Annotated[Decimal, Field(gt=0, max_digits=14, decimal_places=2)] | None = None
    applicant_age: int | None = Field(default=None, ge=0, le=120)
    annual_income: Annotated[Decimal, Field(ge=0, max_digits=14, decimal_places=2)] | None = None
    business_sector: Literal["manufacturing", "services", "trading", "agri_allied"] | None = None
    is_greenfield: bool | None = None
    provided_documents: list[str] = Field(default_factory=list, max_length=50)
    beneficiary_profile: list[Literal[
        "individual", "woman", "sc_st", "self_help_group", "fpo", "cooperative", "micro_enterprise", "rural_poor_household"
    ]] = Field(default_factory=list, max_length=8)

    @model_validator(mode="after")
    def require_business_context(self) -> "SchemeRecommendationRequest":
        if self.business_idea_id is None and self.business_category is None:
            raise ValueError("Provide a business idea or business category")
        return self


class EligibilityCheck(BaseModel):
    field: str
    status: Literal["PASS", "FAIL", "UNKNOWN"]
    explanation: str
    source_url: str | None = None
    verified_at: date | None = None


class SchemeRecommendation(BaseModel):
    scheme: GovernmentSchemeRead
    relevance_score: int = Field(ge=0, le=100)
    relevance_explanation: str
    checks_to_confirm: list[str]
    eligibility_confirmed: Literal[False] = False
    eligibility_status: Literal["PASS", "FAIL", "UNKNOWN"] = "UNKNOWN"
    eligibility_checks: list[EligibilityCheck] = Field(default_factory=list)
    eligibility_notice: str = "This rules-based check is informational and is not a government eligibility or approval decision."


class SchemeRecommendationList(BaseModel):
    items: list[SchemeRecommendation]
    notice: str = "This is an advisory relevance filter, not a government eligibility decision or loan approval."


class MoneyFigure(BaseModel):
    model_config = ConfigDict(extra="forbid")

    amount: Amount
    source: Literal["user_provided", "calculator", "catalog_estimate"]
    basis: str = Field(min_length=3, max_length=300)


class PotentialSchemeMention(BaseModel):
    slug: str
    name: str
    verification_status: SchemeStatus
    official_source_url: str
    note: str


class BusinessPlanContent(BaseModel):
    model_config = ConfigDict(extra="forbid")

    business_name: str = Field(min_length=2, max_length=160)
    business_category: str = Field(min_length=2, max_length=120)
    business_overview: str = Field(min_length=10, max_length=4000)
    target_customers: str = Field(min_length=3, max_length=2000)
    market_opportunity: str = Field(min_length=10, max_length=4000)
    products_services: list[str] = Field(min_length=1, max_length=20)
    required_investment: MoneyFigure
    equipment_requirements: list[str] = Field(max_length=30)
    estimated_monthly_expenses: MoneyFigure
    estimated_monthly_revenue: MoneyFigure
    estimated_monthly_profit: MoneyFigure
    marketing_strategy: str = Field(min_length=10, max_length=4000)
    operational_plan: str = Field(min_length=10, max_length=4000)
    risks_and_challenges: list[str] = Field(min_length=1, max_length=20)
    mitigation_strategies: list[str] = Field(min_length=1, max_length=20)
    funding_requirements: str = Field(min_length=5, max_length=2000)
    potential_relevant_schemes: list[PotentialSchemeMention] = Field(max_length=10)
    implementation_roadmap: list[str] = Field(min_length=1, max_length=20)
    assumptions: list[str] = Field(max_length=30)


class BusinessPlanNarrative(BaseModel):
    """The provider may write narrative only; all money and scheme facts are backend supplied."""

    model_config = ConfigDict(extra="forbid")

    business_overview: str = Field(min_length=10, max_length=4000)
    target_customers: str = Field(min_length=3, max_length=2000)
    market_opportunity: str = Field(min_length=10, max_length=4000)
    products_services: list[str] = Field(min_length=1, max_length=20)
    marketing_strategy: str = Field(min_length=10, max_length=4000)
    operational_plan: str = Field(min_length=10, max_length=4000)
    risks_and_challenges: list[str] = Field(min_length=1, max_length=20)
    mitigation_strategies: list[str] = Field(min_length=1, max_length=20)
    funding_requirements: str = Field(min_length=5, max_length=2000)
    implementation_roadmap: list[str] = Field(min_length=1, max_length=20)
    assumptions: list[str] = Field(max_length=30)


class PlanInvestmentInputs(BaseModel):
    model_config = ConfigDict(extra="forbid")

    equipment_cost: Annotated[Decimal, Field(ge=0, max_digits=14, decimal_places=2)] = Decimal("0")
    setup_cost: Annotated[Decimal, Field(ge=0, max_digits=14, decimal_places=2)] = Decimal("0")
    initial_inventory: Annotated[Decimal, Field(ge=0, max_digits=14, decimal_places=2)] = Decimal("0")
    license_and_registration_cost: Annotated[Decimal, Field(ge=0, max_digits=14, decimal_places=2)] = Decimal("0")
    working_capital: Annotated[Decimal, Field(ge=0, max_digits=14, decimal_places=2)] = Decimal("0")


class PlanMonthlyInputs(BaseModel):
    model_config = ConfigDict(extra="forbid")

    monthly_revenue: Annotated[Decimal, Field(ge=0, max_digits=14, decimal_places=2)]
    raw_material_expenses: Annotated[Decimal, Field(ge=0, max_digits=14, decimal_places=2)] = Decimal("0")
    rent: Annotated[Decimal, Field(ge=0, max_digits=14, decimal_places=2)] = Decimal("0")
    electricity: Annotated[Decimal, Field(ge=0, max_digits=14, decimal_places=2)] = Decimal("0")
    salaries: Annotated[Decimal, Field(ge=0, max_digits=14, decimal_places=2)] = Decimal("0")
    transportation: Annotated[Decimal, Field(ge=0, max_digits=14, decimal_places=2)] = Decimal("0")
    other_expenses: Annotated[Decimal, Field(ge=0, max_digits=14, decimal_places=2)] = Decimal("0")


class BusinessPlanGenerateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    business_idea_id: UUID | None = None
    business_name: str | None = Field(default=None, min_length=2, max_length=160)
    business_category: str | None = Field(default=None, min_length=2, max_length=120)
    target_customers: str | None = Field(default=None, max_length=1000)
    language: Language | None = None
    investment_inputs: PlanInvestmentInputs | None = None
    monthly_financial_inputs: PlanMonthlyInputs | None = None

    @model_validator(mode="after")
    def require_business_and_financial_source(self) -> "BusinessPlanGenerateRequest":
        if self.business_idea_id is None and (self.business_name is None or self.business_category is None):
            raise ValueError("Provide a catalog business idea or both a business name and category")
        if self.business_idea_id is None and (
            self.investment_inputs is None or self.monthly_financial_inputs is None
        ):
            raise ValueError("Without a catalog idea, provide investment and monthly financial inputs")
        return self


class BusinessPlanCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=2, max_length=180)
    language: Language
    business_idea_id: UUID | None = None
    plan_data: BusinessPlanContent


class BusinessPlanUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str | None = Field(default=None, min_length=2, max_length=180)
    language: Language | None = None
    plan_data: BusinessPlanContent | None = None

    @model_validator(mode="after")
    def require_update_field(self) -> "BusinessPlanUpdateRequest":
        if not self.model_fields_set:
            raise ValueError("At least one plan field must be supplied")
        if any(getattr(self, field) is None for field in self.model_fields_set):
            raise ValueError("Plan fields cannot be null")
        return self


class BusinessPlanRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    title: str
    language: Language
    business_idea_id: UUID | None
    plan_data: BusinessPlanContent
    created_at: datetime
    updated_at: datetime


class BusinessPlanList(BaseModel):
    items: list[BusinessPlanRead]
    total: int


class ChatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    message: str = Field(min_length=1, max_length=4000)
    language: Language | None = None
    calculation_type: Literal["investment", "profit", "emi", "break-even"] | None = None
    calculation_inputs: dict[str, Any] | None = Field(default=None, max_length=30)

    @model_validator(mode="after")
    def validate_calculation_pair(self) -> "ChatRequest":
        if (self.calculation_type is None) != (self.calculation_inputs is None):
            raise ValueError("calculation_type and calculation_inputs must be supplied together")
        return self


class AssistantReply(BaseModel):
    answer: str = Field(min_length=1, max_length=12000)
    language: Language
    calculation: dict[str, Any] | None = None
    note: str = "Guidance is informational. Verify financial and scheme decisions with qualified providers."


GovernmentSchemeListEnvelope = APIResponse[SchemeList]
SchemeRecommendationEnvelope = APIResponse[SchemeRecommendationList]
BusinessPlanEnvelope = APIResponse[BusinessPlanRead]
BusinessPlanListEnvelope = APIResponse[BusinessPlanList]
AssistantReplyEnvelope = APIResponse[AssistantReply]
