"""Add the source-backed Stand-Up India loan/project-cost limit.

This migration changes only the structured eligibility rules for that scheme.
It deliberately leaves verification status, verification date, and every other
scheme field untouched.
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "20261212_05"
down_revision: Union[str, None] = "20261212_04"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


PROJECT_COST_RULE = {
    "field": "loan_amount",
    "op": "lte_ratio_of",
    "other_field": "project_cost",
    "value": 0.85,
    "source_url": "https://www.pib.gov.in/PressReleasePage.aspx?PRID=2334978&lang=1&reg=3",
    "source_note": "PIB states the loan may be up to 85% of project cost.",
    "verified_at": "2026-11-11",
}


def upgrade() -> None:
    bind = op.get_bind()
    schemes = sa.table(
        "government_schemes",
        sa.column("slug", sa.String()),
        sa.column("eligibility_rules", sa.JSON()),
    )
    rules = bind.execute(
        sa.select(schemes.c.eligibility_rules).where(schemes.c.slug == "stand-up-india")
    ).scalar_one_or_none()
    if rules is None:
        raise RuntimeError("Stand-Up India record is required for the scoped eligibility migration")
    if not isinstance(rules, list):
        raise RuntimeError("Stand-Up India eligibility rules are not a JSON list")

    exists = any(
        isinstance(rule, dict)
        and rule.get("field") == PROJECT_COST_RULE["field"]
        and rule.get("op") == PROJECT_COST_RULE["op"]
        and rule.get("other_field") == PROJECT_COST_RULE["other_field"]
        and rule.get("source_url") == PROJECT_COST_RULE["source_url"]
        for rule in rules
    )
    if not exists:
        bind.execute(
            schemes.update()
            .where(schemes.c.slug == "stand-up-india")
            .values(eligibility_rules=[*rules, PROJECT_COST_RULE])
        )


def downgrade() -> None:
    bind = op.get_bind()
    schemes = sa.table(
        "government_schemes",
        sa.column("slug", sa.String()),
        sa.column("eligibility_rules", sa.JSON()),
    )
    rules = bind.execute(
        sa.select(schemes.c.eligibility_rules).where(schemes.c.slug == "stand-up-india")
    ).scalar_one_or_none()
    if isinstance(rules, list):
        remaining = [
            rule for rule in rules
            if not (
                isinstance(rule, dict)
                and rule.get("field") == PROJECT_COST_RULE["field"]
                and rule.get("op") == PROJECT_COST_RULE["op"]
                and rule.get("other_field") == PROJECT_COST_RULE["other_field"]
                and rule.get("source_url") == PROJECT_COST_RULE["source_url"]
            )
        ]
        bind.execute(
            schemes.update()
            .where(schemes.c.slug == "stand-up-india")
            .values(eligibility_rules=remaining)
        )
