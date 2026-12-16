import json
from datetime import date
from pathlib import Path
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.business import BusinessIdea
from app.models.part4 import GovernmentScheme
from app.schemas.part4 import SchemeRecommendation, SchemeRecommendationRequest
from app.services.scheme_eligibility import assess_scheme_eligibility

DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "government_schemes.json"
SCHEME_NOTICE = "This is an advisory relevance filter, not a government eligibility decision or loan approval."


def seed_government_schemes(db: Session) -> int:
    dataset = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    verified_on = date.fromisoformat(dataset["verified_on"])
    for item in dataset["schemes"]:
        values = {key: value for key, value in item.items() if key != "slug"}
        values["last_verified_at"] = date.fromisoformat(item.get("last_verified_at", verified_on.isoformat()))
        scheme = db.scalar(select(GovernmentScheme).where(GovernmentScheme.slug == item["slug"]))
        if scheme is None:
            db.add(GovernmentScheme(slug=item["slug"], **values))
        # The seed file is for first-time catalog setup only. A rerun must not
        # reset reviewer verification status, dates, or manually maintained
        # scheme details; reviewed changes belong in an explicit migration.
    db.commit()
    return len(dataset["schemes"])


def list_schemes(db: Session) -> list[GovernmentScheme]:
    return list(
        db.scalars(
            select(GovernmentScheme)
            .where(GovernmentScheme.is_active.is_(True))
            .order_by(GovernmentScheme.name)
        ).all()
    )


def get_scheme(db: Session, scheme_id: UUID | str) -> GovernmentScheme | None:
    statement = select(GovernmentScheme).where(GovernmentScheme.is_active.is_(True))
    if isinstance(scheme_id, UUID):
        statement = statement.where(GovernmentScheme.id == scheme_id)
    else:
        try:
            scheme_uuid = UUID(scheme_id)
        except ValueError:
            statement = statement.where(GovernmentScheme.slug == scheme_id)
        else:
            statement = statement.where(GovernmentScheme.id == scheme_uuid)
    return db.scalar(statement)


def _business_terms(request: SchemeRecommendationRequest, idea: BusinessIdea | None) -> set[str]:
    raw = " ".join(
        part for part in (
            request.business_category or "",
            idea.name if idea else "",
            idea.category.slug if idea else "",
            idea.category.name if idea else "",
        ) if part
    ).lower().replace("-", "_").replace("/", " ")
    terms = {term for term in raw.replace(",", " ").split() if len(term) > 2}
    if "food" in terms or "processing" in terms or "food_processing" in raw:
        terms.add("food_processing")
    if "agriculture" in terms or "agri" in terms or "farming" in terms:
        terms.add("agriculture_allied")
    if "retail" in terms or "grocery" in terms or "kirana" in terms:
        terms.update({"retail", "trading"})
    if idea is not None:
        terms.update(skill.lower().replace(" ", "_") for skill in idea.required_skills)
    return terms


def _relevance(scheme: GovernmentScheme, request: SchemeRecommendationRequest, idea: BusinessIdea | None) -> SchemeRecommendation | None:
    terms = _business_terms(request, idea)
    business_match = any(
        tag in terms or tag.replace("_", " ") in " ".join(terms)
        or (tag.endswith("_allied") and tag.removesuffix("_allied") in terms)
        for tag in scheme.business_tags
    )
    beneficiary_match = bool(set(request.beneficiary_profile) & set(scheme.beneficiary_tags))
    location_match = request.environment == "rural" and "rural_poor_household" in scheme.beneficiary_tags
    if not business_match and not beneficiary_match and not location_match:
        return None

    score = (45 if business_match else 0) + (40 if beneficiary_match else 0) + (15 if location_match else 0)
    reasons: list[str] = []
    if business_match:
        reasons.append("The stated business idea or category is related to this scheme's published focus areas.")
    if beneficiary_match:
        reasons.append("A supplied beneficiary profile appears in the scheme's target-group summary.")
    if location_match:
        reasons.append("The rural location is consistent with the mission's rural livelihood focus.")
    checks = [
        "Confirm current scheme availability, detailed eligibility, documents, and application steps with the official source.",
        "A bank, ministry, or implementing agency makes the actual eligibility and funding decision.",
    ]
    if scheme.verification_status != "verified":
        checks.insert(0, scheme.status_note)
    if request.project_cost is not None:
        checks.append("Project cost alone does not establish an eligible loan amount or approval.")
    if request.state:
        checks.append(f"Verify state-specific implementation details for {request.state} with the local implementing agency.")
    eligibility_status, eligibility_checks = assess_scheme_eligibility(scheme, request)
    if eligibility_status == "UNKNOWN":
        checks.extend(
            check.explanation for check in eligibility_checks if check.status == "UNKNOWN"
        )
    return SchemeRecommendation(
        scheme=scheme,
        relevance_score=score,
        relevance_explanation=" ".join(reasons),
        checks_to_confirm=checks,
        eligibility_status=eligibility_status,
        eligibility_checks=eligibility_checks,
    )


def recommend_schemes(
    db: Session, request: SchemeRecommendationRequest
) -> list[SchemeRecommendation]:
    idea = None
    if request.business_idea_id is not None:
        idea = db.scalar(
            select(BusinessIdea)
            .where(BusinessIdea.id == request.business_idea_id, BusinessIdea.is_active.is_(True))
            .options(selectinload(BusinessIdea.category))
        )
        if idea is None:
            return []
    schemes = list_schemes(db)
    recommendations = [
        item
        for scheme in schemes
        if (item := _relevance(scheme, request, idea)) is not None
    ]
    return sorted(recommendations, key=lambda item: (-item.relevance_score, item.scheme.name))
