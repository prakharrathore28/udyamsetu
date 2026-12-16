import os

import pytest
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import text

from app.database.connection import engine


@pytest.mark.skipif(
    os.getenv("UDYAM_RUN_DB_INTEGRATION") != "1",
    reason="Set UDYAM_RUN_DB_INTEGRATION=1 to run against configured PostgreSQL",
)
def test_postgresql_connection_runs_select_one_on_udyam_setu() -> None:
    try:
        with engine.connect() as connection:
            result = connection.scalar(text("SELECT 1"))
            database_name = connection.scalar(text("SELECT current_database()"))
    except SQLAlchemyError:
        # Driver tracebacks can include connection parameters; keep credentials out of test output.
        pytest.fail("PostgreSQL integration connection failed; connection details are redacted.", pytrace=False)

    assert result == 1
    assert database_name == "udyam_setu"
