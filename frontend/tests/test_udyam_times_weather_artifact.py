import importlib
import io
import json
from pathlib import Path
import zipfile

import pytest

ROOT = Path(__file__).resolve().parents[2]


def test_restore_weather_only_and_reject_invalid_archive(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT / "frontend/scripts"))
    module = importlib.import_module("udyam_times_weather_artifact")
    original = (ROOT / "frontend/assets/udyam-times-market.json").read_bytes()
    target = tmp_path / "market.json"
    target.write_bytes(original)
    monkeypatch.setattr(module, "SNAPSHOT", target)
    baseline = json.loads(original.decode("utf-8-sig"))
    weather = baseline["weather"]

    def archive(base, content):
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, "w") as z:
            z.writestr("base-sha256.txt", base)
            z.writestr("weather.json", json.dumps(content))
        return stream.getvalue()

    assert not module.restore_archive(archive("different", weather), "baseline")
    assert target.read_bytes() == original
    with pytest.raises(ValueError):
        module.restore_archive(archive("baseline", {"records": "invalid"}), "baseline")
    assert target.read_bytes() == original
    assert module.restore_archive(archive("baseline", weather), "baseline")
    restored = json.loads(target.read_text(encoding="utf-8"))
    assert restored == baseline
