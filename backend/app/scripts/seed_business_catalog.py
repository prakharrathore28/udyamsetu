import logging

from sqlalchemy.exc import SQLAlchemyError

from app.database.connection import SessionLocal
from app.services.business_seed import seed_business_catalog

logger = logging.getLogger(__name__)


def main() -> None:
    with SessionLocal() as db:
        try:
            category_count, idea_count = seed_business_catalog(db)
        except SQLAlchemyError:
            db.rollback()
            logger.error("Business catalog seed failed")
            raise SystemExit("Business catalog seed failed; database details were omitted") from None
    print(f"Seeded {category_count} categories and {idea_count} business ideas.")


if __name__ == "__main__":
    main()
