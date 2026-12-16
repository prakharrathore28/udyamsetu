from app.database.connection import engine


def initialize_database() -> None:
    """Database schema changes are managed by Alembic, not automatic table creation."""
    engine.dispose()
