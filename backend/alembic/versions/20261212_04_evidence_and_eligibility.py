"""Add sourced market evidence and structured scheme criteria.

Revision ID: 20261212_04
Revises: 20261126_03
Create Date: 2026-12-12
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "20261212_04"
down_revision: Union[str, None] = "20261126_03"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


STAND_UP_RULES = [
    {
        "field": "beneficiary_profile",
        "op": "any_of",
        "value": ["woman", "sc_st"],
        "source_url": "https://www.pib.gov.in/PressReleasePage.aspx?PRID=2334978&lang=1&reg=3",
        "source_note": "PIB states eligible borrowers include women, SC and ST entrepreneurs.",
        "verified_at": "2026-11-11",
    },
    {
        "field": "is_greenfield",
        "op": "eq",
        "value": True,
        "source_url": "https://www.pib.gov.in/PressReleasePage.aspx?PRID=2334978&lang=1&reg=3",
        "source_note": "PIB states support is for setting up new/greenfield enterprises.",
        "verified_at": "2026-11-11",
    },
    {
        "field": "business_sector",
        "op": "in",
        "value": ["manufacturing", "services", "trading", "agri_allied"],
        "source_url": "https://www.pib.gov.in/PressReleasePage.aspx?PRID=2334978&lang=1&reg=3",
        "source_note": "PIB lists manufacturing, services, trading and agri-allied activities.",
        "verified_at": "2026-11-11",
    },
    {
        "field": "loan_amount",
        "op": "gt",
        "value": 1000000,
        "source_url": "https://www.pib.gov.in/PressReleasePage.aspx?PRID=2334978&lang=1&reg=3",
        "source_note": "PIB describes eligible loan amounts above INR 10 lakh.",
        "verified_at": "2026-11-11",
    },
    {
        "field": "loan_amount",
        "op": "lte",
        "value": 10000000,
        "source_url": "https://www.pib.gov.in/PressReleasePage.aspx?PRID=2334978&lang=1&reg=3",
        "source_note": "PIB describes loans up to INR 1 crore.",
        "verified_at": "2026-11-11",
    },
]


def upgrade() -> None:
    op.add_column(
        "government_schemes",
        sa.Column("eligibility_rules", sa.JSON(), nullable=False, server_default=sa.text("'[]'")),
    )
    op.add_column(
        "government_schemes",
        sa.Column("eligibility_rules_complete", sa.Boolean(), nullable=False, server_default=sa.false()),
    )
    # This is a scoped enrichment of one existing record with facts checked
    # against its official PIB source. All other scheme fields/statuses remain.
    bind = op.get_bind()
    schemes = sa.table(
        "government_schemes",
        sa.column("slug", sa.String()),
        sa.column("eligibility_rules", sa.JSON()),
        sa.column("eligibility_rules_complete", sa.Boolean()),
    )
    bind.execute(
        schemes.update()
        .where(schemes.c.slug == "stand-up-india")
        .values(eligibility_rules=STAND_UP_RULES, eligibility_rules_complete=False)
    )
    op.create_table(
        "market_evidence",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("geography_level", sa.String(length=20), nullable=False),
        sa.Column("geography_name", sa.String(length=160), nullable=False),
        sa.Column("state", sa.String(length=100), nullable=False),
        sa.Column("district", sa.String(length=120), nullable=True),
        sa.Column("subdistrict", sa.String(length=120), nullable=True),
        sa.Column("village", sa.String(length=160), nullable=True),
        sa.Column("category_slug", sa.String(length=80), nullable=True),
        sa.Column("evidence_type", sa.String(length=32), nullable=False),
        sa.Column("value", sa.Numeric(16, 2), nullable=True),
        sa.Column("unit", sa.String(length=40), nullable=False),
        sa.Column("source_name", sa.String(length=180), nullable=False),
        sa.Column("source_url", sa.String(length=1000), nullable=False),
        sa.Column("source_reference_date", sa.Date(), nullable=True),
        sa.Column("collected_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("verified_at", sa.Date(), nullable=True),
        sa.Column("verification_status", sa.String(length=20), nullable=False, server_default=sa.text("'unverified'")),
        sa.Column("methodology", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.CheckConstraint("geography_level IN ('state', 'district', 'subdistrict', 'village')", name="ck_market_evidence_geography_level"),
        sa.CheckConstraint("evidence_type IN ('population', 'competitor_count', 'demand_indicator', 'price_observation')", name="ck_market_evidence_type"),
        sa.CheckConstraint("verification_status IN ('verified', 'unverified')", name="ck_market_evidence_verification_status"),
        sa.CheckConstraint("value IS NULL OR value >= 0", name="ck_market_evidence_value_nonnegative"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_market_evidence_geography", "market_evidence", ["state", "district", "subdistrict", "village"])
    op.create_index("ix_market_evidence_category_type", "market_evidence", ["category_slug", "evidence_type"])


def downgrade() -> None:
    op.drop_index("ix_market_evidence_category_type", table_name="market_evidence")
    op.drop_index("ix_market_evidence_geography", table_name="market_evidence")
    op.drop_table("market_evidence")
    op.drop_column("government_schemes", "eligibility_rules_complete")
    op.drop_column("government_schemes", "eligibility_rules")
