"""Stage validated public snapshots for human review. Never publish or overwrite."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "frontend/scripts"))
from validate_udyam_times_news import validate as validate_news
from validate_udyam_times_market import validate as validate_market


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--news", type=Path)
    parser.add_argument("--market", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    if output == ROOT or ROOT in output.parents or output.exists():
        parser.error("Output must be a new directory outside the project")
    inputs = [(args.news, "udyam-times.json", validate_news),
              (args.market, "udyam-times-market.json", validate_market)]
    staged = []
    for source, name, validator in inputs:
        if source is None:
            continue
        if not source.is_file() or source.stat().st_size > 8_000_000:
            parser.error("Snapshot missing or too large")
        raw = source.read_bytes()
        value = json.loads(raw.decode("utf-8-sig"))
        errors = validator(value)
        if errors:
            parser.error("Snapshot validation failed")
        staged.append((name, raw))
    if not staged:
        parser.error("Provide at least one snapshot")
    output.mkdir(parents=True, exist_ok=False)
    manifest = {}
    for name, raw in staged:
        (output / name).write_bytes(raw)
        manifest[name] = hashlib.sha256(raw).hexdigest()
    (output / "review-manifest.json").write_text(json.dumps(
        {"status": "review-required", "sha256": manifest}, indent=2), encoding="utf-8")
    print("Validated snapshots staged for review. No repository files were changed.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, TypeError):
        raise SystemExit("Snapshot staging failed; inspect inputs privately")
