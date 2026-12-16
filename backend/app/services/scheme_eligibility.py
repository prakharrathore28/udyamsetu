"""Conservative three-state evaluator for source-backed scheme conditions."""

from datetime import date
from decimal import Decimal, InvalidOperation
from urllib.parse import urlparse
from typing import Any

from app.models.part4 import GovernmentScheme
from app.schemas.part4 import EligibilityCheck, SchemeRecommendationRequest


def _context(request: SchemeRecommendationRequest) -> dict[str, Any]:
    return {
        "state": request.state,
        "annual_income": request.annual_income,
        "applicant_age": request.applicant_age,
        "business_category": request.business_category,
        "business_sector": request.business_sector,
        "project_cost": request.project_cost,
        "loan_amount": request.loan_amount,
        "beneficiary_profile": request.beneficiary_profile,
        "is_greenfield": request.is_greenfield,
        "provided_documents": request.provided_documents,
    }


def _verified_rule(rule: dict[str, Any], scheme: GovernmentScheme) -> tuple[str, date] | None:
    source_url = rule.get("source_url")
    verified_at = rule.get("verified_at")
    if not isinstance(source_url, str) or not isinstance(verified_at, str):
        return None
    try:
        source = urlparse(source_url)
        scheme_source = urlparse(scheme.official_source_url)
        source_date = date.fromisoformat(verified_at)
    except (ValueError, TypeError):
        return None
    if source.scheme != "https" or not source.hostname or source.hostname != scheme_source.hostname:
        return None
    if source_date > date.today():
        return None
    return source_url, source_date


def _compare(actual: Any, op: str, expected: Any) -> bool:
    if op in {"gt", "gte", "lt", "lte"}:
        actual_number = Decimal(str(actual))
        expected_number = Decimal(str(expected))
        return {
            "gt": actual_number > expected_number,
            "gte": actual_number >= expected_number,
            "lt": actual_number < expected_number,
            "lte": actual_number <= expected_number,
        }[op]
    if op == "eq":
        if isinstance(actual, str) and isinstance(expected, str):
            return actual.casefold() == expected.casefold()
        return actual == expected
    if op == "in":
        if isinstance(actual, str):
            return actual.casefold() in {str(value).casefold() for value in expected}
        return actual in expected
    if op == "any_of":
        return bool(set(actual) & set(expected))
    if op == "contains_all":
        return set(expected).issubset(set(actual))
    raise ValueError("Unsupported eligibility operator")


def assess_scheme_eligibility(
    scheme: GovernmentScheme, request: SchemeRecommendationRequest
) -> tuple[str, list[EligibilityCheck]]:
    context = _context(request)
    checks: list[EligibilityCheck] = []
    rules = scheme.eligibility_rules if isinstance(scheme.eligibility_rules, list) else []

    for rule in rules:
        if not isinstance(rule, dict):
            checks.append(EligibilityCheck(
                field="eligibility_rule", status="UNKNOWN",
                explanation="A stored rule is malformed and was not evaluated.",
            ))
            continue
        field = rule.get("field") if isinstance(rule.get("field"), str) else "eligibility_rule"
        verified = _verified_rule(rule, scheme)
        actual = context.get(field)
        source_url, verified_at = verified if verified else (None, None)
        if not verified:
            checks.append(EligibilityCheck(
                field=field, status="UNKNOWN",
                explanation="This condition has no valid same-scheme official source and verification date; it was not evaluated.",
            ))
            continue
        if actual is None or (isinstance(actual, list) and not actual):
            checks.append(EligibilityCheck(
                field=field, status="UNKNOWN",
                explanation=f"Provide {field.replace('_', ' ')} to evaluate this source-backed condition.",
                source_url=source_url, verified_at=verified_at,
            ))
            continue
        try:
            op = str(rule.get("op", ""))
            if op == "lte_ratio_of":
                other_field = rule.get("other_field")
                other_actual = context.get(other_field) if isinstance(other_field, str) else None
                if other_actual is None:
                    checks.append(EligibilityCheck(
                        field=field, status="UNKNOWN",
                        explanation=f"Provide {other_field.replace('_', ' ')} to evaluate this source-backed condition." if isinstance(other_field, str) else "This condition is missing its comparison field.",
                        source_url=source_url, verified_at=verified_at,
                    ))
                    continue
                passed = Decimal(str(actual)) <= Decimal(str(other_actual)) * Decimal(str(rule.get("value")))
            else:
                passed = _compare(actual, op, rule.get("value"))
        except (InvalidOperation, TypeError, ValueError):
            checks.append(EligibilityCheck(
                field=field, status="UNKNOWN",
                explanation="This condition could not be evaluated from the supplied information.",
                source_url=source_url, verified_at=verified_at,
            ))
            continue
        checks.append(EligibilityCheck(
            field=field,
            status="PASS" if passed else "FAIL",
            explanation=str(rule.get("source_note") or f"Source-backed {field.replace('_', ' ')} condition."),
            source_url=source_url,
            verified_at=verified_at,
        ))

    if not scheme.eligibility_rules_complete:
        checks.append(EligibilityCheck(
            field="rules_completeness", status="UNKNOWN",
            explanation=(
                "The complete official criteria and document checklist are not structured and verified. "
                "Age, income, state, investment, and other conditions remain unconfirmed unless listed above."
            ),
        ))
    if not scheme.required_documents or "not" in scheme.document_checklist_status.casefold() or "verify" in scheme.document_checklist_status.casefold():
        checks.append(EligibilityCheck(
            field="required_documents", status="UNKNOWN",
            explanation="The available document checklist is not confirmed complete; check the official application source.",
            source_url=scheme.official_source_url,
            verified_at=scheme.last_verified_at,
        ))

    if any(check.status == "FAIL" for check in checks):
        status = "FAIL"
    elif any(check.status == "UNKNOWN" for check in checks) or not checks:
        status = "UNKNOWN"
    else:
        status = "PASS"
    return status, checks
