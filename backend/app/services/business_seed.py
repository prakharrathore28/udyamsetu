import json
from pathlib import Path
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.business import BusinessCategory, BusinessIdea

CATALOG_PATH = Path(__file__).resolve().parents[1] / "data" / "business_catalog.json"


def load_catalog_data() -> dict[str, Any]:
    with CATALOG_PATH.open(encoding="utf-8") as catalog_file:
        return json.load(catalog_file)


def seed_business_catalog(db: Session) -> tuple[int, int]:
    """Idempotently insert or refresh the maintained business catalog dataset."""
    data = load_catalog_data()
    categories: dict[str, BusinessCategory] = {}
    for item in data["categories"]:
        category = db.scalar(select(BusinessCategory).where(BusinessCategory.slug == item["slug"]))
        if category is None:
            category = BusinessCategory(slug=item["slug"], name=item["name"])
            db.add(category)
        category.name = item["name"]
        category.description = item["description"]
        category.is_active = True
        categories[item["slug"]] = category

    db.flush()
    for item in data["ideas"]:
        idea = db.scalar(select(BusinessIdea).where(BusinessIdea.slug == item["slug"]))
        if idea is None:
            idea = BusinessIdea(slug=item["slug"], name=item["name"], category_id=categories[item["category"]].id)
            db.add(idea)
        idea.slug = item["slug"]
        idea.name = item["name"]
        idea.category_id = categories[item["category"]].id
        idea.description = item["description"]
        idea.target_customer = item["target_customer"]
        idea.required_skills = item["required_skills"]
        idea.difficulty_level = item["difficulty_level"]
        idea.rural_suitability = item["rural_suitability"]
        idea.urban_suitability = item["urban_suitability"]
        idea.minimum_investment, idea.maximum_investment = item["investment"]
        idea.equipment_requirements = item["equipment"]
        idea.raw_material_requirements = item["materials"]
        idea.expected_monthly_revenue_min, idea.expected_monthly_revenue_max = item["revenue"]
        idea.expected_monthly_expenses_min, idea.expected_monthly_expenses_max = item["expenses"]
        idea.expected_monthly_profit_min, idea.expected_monthly_profit_max = item["profit"]
        idea.required_space_sqm = item["space_sqm"]
        idea.workers_min, idea.workers_max = item["workers"]
        idea.risk_level = item["risk"]
        idea.scalability = item["scalability"]
        idea.seasonal_dependency = item["seasonal"]
        idea.is_active = True

    db.commit()
    return len(data["categories"]), len(data["ideas"])
