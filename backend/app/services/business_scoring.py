from decimal import Decimal
from math import floor
from typing import Any

from app.models.business import BusinessIdea
from app.schemas.business import BusinessAssessmentRequest

RECOMMENDATION_WEIGHTS = {
    "budget_match": 30,
    "location_suitability": 20,
    "skill_match": 15,
    "space_match": 15,
    "risk_compatibility": 10,
    "interest_match": 10,
}


def _budget_points(budget: Decimal, minimum: Decimal, maximum: Decimal, weight: int) -> int:
    if budget >= maximum:
        return weight
    if budget >= minimum:
        return max(1, floor(weight * 0.8))
    if minimum <= 0:
        return weight
    return min(weight, floor(weight * float(budget / minimum)))


def _location_points(idea: BusinessIdea, environment: str, weight: int) -> int:
    if environment == "rural":
        return weight if idea.rural_suitability else 0
    if environment == "urban":
        return weight if idea.urban_suitability else 0
    if idea.rural_suitability and idea.urban_suitability:
        return weight
    return floor(weight * 0.7) if idea.rural_suitability or idea.urban_suitability else 0


def _skill_points(idea: BusinessIdea, skills: list[str], weight: int) -> int:
    required = [term.casefold() for term in idea.required_skills]
    if not required:
        return weight
    if not skills:
        return floor(weight / 2)
    matches = sum(any(req in skill or skill in req for skill in skills) for req in required)
    return floor(weight * matches / len(required))


def _space_points(idea: BusinessIdea, available: Decimal | None, weight: int) -> int:
    required = Decimal(str(idea.required_space_sqm or 0))
    if required <= 0:
        return weight
    if available is None:
        return floor(weight / 2)
    return min(weight, floor(weight * float(available / required)))


def _risk_points(idea: BusinessIdea, tolerance: str, weight: int) -> int:
    risk_order = {"low": 1, "medium": 2, "high": 3}
    tolerance_order = {"low": 1, "medium": 2, "high": 3}
    return weight if risk_order[idea.risk_level] <= tolerance_order[tolerance] else floor(weight / 2)


def _interest_points(idea: BusinessIdea, interests: list[str], weight: int) -> int:
    if not interests:
        return floor(weight / 2)
    terms = [idea.name, idea.slug, idea.category.name, idea.category.slug, idea.description]
    haystack = " ".join(terms).casefold()
    return weight if any(interest in haystack or haystack in interest for interest in interests) else 0


def recommendation_score(idea: BusinessIdea, request: BusinessAssessmentRequest) -> tuple[int, dict[str, int]]:
    parts = {
        "budget_match": _budget_points(
            request.investment_budget, Decimal(idea.minimum_investment), Decimal(idea.maximum_investment), 30
        ),
        "location_suitability": _location_points(idea, request.environment, 20),
        "skill_match": _skill_points(idea, request.skills, 15),
        "space_match": _space_points(idea, request.available_space_sqm, 15),
        "risk_compatibility": _risk_points(idea, request.risk_tolerance, 10),
        "interest_match": _interest_points(idea, request.interests, 10),
    }
    return sum(parts.values()), parts


def missing_requirements(idea: BusinessIdea, request: BusinessAssessmentRequest) -> list[str]:
    missing: list[str] = []
    if request.investment_budget < Decimal(idea.minimum_investment):
        gap = Decimal(idea.minimum_investment) - request.investment_budget
        missing.append(f"Additional estimated investment of INR {gap:,.0f} to reach the catalog minimum")
    unmatched = [
        skill for skill in idea.required_skills
        if not any(skill.casefold() in provided or provided in skill.casefold() for provided in request.skills)
    ]
    if unmatched:
        missing.append("Skills to develop or source: " + ", ".join(unmatched))
    required_space = Decimal(str(idea.required_space_sqm or 0))
    if required_space > 0 and request.available_space_sqm is None:
        missing.append(f"Confirm access to about {required_space:g} square metres of space")
    elif required_space > 0 and request.available_space_sqm is not None and request.available_space_sqm < required_space:
        missing.append(f"About {required_space - request.available_space_sqm:g} additional square metres of space")
    suitable = idea.rural_suitability if request.environment == "rural" else idea.urban_suitability
    if request.environment == "semi_urban":
        suitable = idea.rural_suitability or idea.urban_suitability
    if not suitable:
        missing.append(f"Catalog suitability for {request.environment.replace('_', ' ')} locations")
    return missing


def recommendation_details(idea: BusinessIdea, request: BusinessAssessmentRequest) -> dict[str, Any]:
    score, breakdown = recommendation_score(idea, request)
    missing = missing_requirements(idea, request)
    advantages: list[str] = []
    if breakdown["budget_match"] >= 24:
        advantages.append("Estimated investment range fits the stated budget")
    if breakdown["location_suitability"] >= 14:
        advantages.append(f"Catalog marks this idea suitable for {request.environment.replace('_', ' ')} settings")
    if breakdown["skill_match"] >= 10:
        advantages.append("Several required skills match the skills provided")
    if Decimal(idea.expected_monthly_profit_min) > 0:
        advantages.append("Catalog includes a positive estimated monthly profit range")

    disadvantages: list[str] = []
    if idea.risk_level == "high":
        disadvantages.append("Catalog risk level is high")
    elif idea.risk_level == "medium":
        disadvantages.append("Catalog risk level is medium")
    if idea.seasonal_dependency:
        disadvantages.append("Demand or production may vary by season")
    disadvantages.extend(missing)
    explanation = (
        f"Rule-based suitability score {score}/100: budget {breakdown['budget_match']}/30, "
        f"location {breakdown['location_suitability']}/20, skills {breakdown['skill_match']}/15, "
        f"space {breakdown['space_match']}/15, risk {breakdown['risk_compatibility']}/10, "
        f"interests {breakdown['interest_match']}/10. This is a deterministic comparison, not an AI prediction. "
        "Local demand, population, competitor counts, and current local prices are not scoring inputs."
    )
    return {
        "recommendation_score": score,
        "score_breakdown": breakdown,
        "suitability_explanation": explanation,
        "advantages": advantages,
        "disadvantages": disadvantages,
        "required_skills": list(idea.required_skills),
        "missing_requirements": missing,
        "evidence_assumptions": [
            "Score inputs are the stated budget, environment, skills, space, risk tolerance, and interests.",
            "Catalog financial ranges are indicative; their source geography and calculation method are not recorded.",
            "No local population, demand, competitor, or price evidence is included in this score.",
        ],
    }


def feasibility_analysis(idea: BusinessIdea, request: BusinessAssessmentRequest) -> dict[str, Any]:
    recommendation, recommendation_parts = recommendation_score(idea, request)
    breakdown = {
        "budget_match": floor(recommendation_parts["budget_match"] * 25 / 30),
        "location_suitability": floor(recommendation_parts["location_suitability"] * 15 / 20),
        "skill_match": recommendation_parts["skill_match"],
        "space_match": recommendation_parts["space_match"],
        "risk_compatibility": recommendation_parts["risk_compatibility"],
        "interest_match": recommendation_parts["interest_match"],
        "estimated_economics": 10 if Decimal(idea.expected_monthly_profit_min) > 0 else (
            5 if Decimal(idea.expected_monthly_profit_max) > 0 else 0
        ),
    }
    score = min(100, sum(breakdown.values()))
    if score >= 80:
        category = "Highly Suitable"
    elif score >= 65:
        category = "Suitable"
    elif score >= 45:
        category = "Potentially Suitable"
    else:
        category = "Not Recommended"

    missing = missing_requirements(idea, request)
    strengths = [
        f"Investment budget earns {breakdown['budget_match']}/25 points",
        f"Location suitability earns {breakdown['location_suitability']}/15 points",
    ]
    if breakdown["skill_match"] >= 10:
        strengths.append("Provided skills match some or all listed requirements")
    if breakdown["estimated_economics"]:
        strengths.append("Catalog estimates a positive monthly profit range")
    risks = [f"Catalog risk level: {idea.risk_level}"]
    if idea.seasonal_dependency:
        risks.append("Seasonal production or demand may affect cash flow")
    risks.extend(missing)
    explanation = (
        f"Score {score}/100 uses budget (25), location (15), skills (15), space (15), "
        f"risk (10), interests (10), and catalog estimated economics (10). "
        f"The estimated monthly revenue range is INR {Decimal(idea.expected_monthly_revenue_min):,.0f}–"
        f"{Decimal(idea.expected_monthly_revenue_max):,.0f}; expenses are INR "
        f"{Decimal(idea.expected_monthly_expenses_min):,.0f}–{Decimal(idea.expected_monthly_expenses_max):,.0f}. "
        "These are catalog estimates, not guaranteed outcomes."
    )
    return {
        "feasibility_score": score,
        "feasibility_category": category,
        "score_breakdown": breakdown,
        "strengths": strengths,
        "risks": risks,
        "missing_requirements": missing,
        "recommendation_explanation": explanation,
        "evidence_assumptions": [
            "Feasibility score combines user inputs with catalog suitability and catalog financial ranges.",
            "Catalog financial ranges are indicative; their source geography and calculation method are not recorded.",
            "No local population, demand, competitor, or price evidence is included in this assessment.",
        ],
    }
