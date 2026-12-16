from pathlib import Path


def test_example_environment_file_uses_placeholders_for_secrets() -> None:
    example = Path(__file__).resolve().parents[1] / ".env.example"
    values = {}
    for line in example.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        values[key.strip()] = value.strip().strip("\"'")

    assert values["SECRET_KEY"].startswith("replace-with-")
    assert values["GEMINI_API_KEY"].startswith("replace-with-your-")
