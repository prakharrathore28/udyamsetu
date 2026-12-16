import json
import logging

from app.core.logging_config import JsonLogFormatter, redact_log_message


def test_release_log_redacts_credential_formats():
    message = "postgresql+psycopg://user:examplepass@db/ app Bearer exampletoken password=examplepass"
    result = redact_log_message(message)
    assert "examplepass" not in result
    assert "exampletoken" not in result
    assert "db/" in result


def test_release_log_omits_exception_details():
    try:
        raise ValueError("private exception detail")
    except ValueError:
        import sys
        record = logging.LogRecord("test", logging.ERROR, __file__, 1, "failure", (), sys.exc_info())
    output = json.loads(JsonLogFormatter().format(record))
    assert output["exception_type"] == "ValueError"
    assert "private exception detail" not in str(output)
