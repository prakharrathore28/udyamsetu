"""Prepare a reviewed local release bundle. Never publishes or modifies the source."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from datetime import datetime, timezone
from validate_udyam_times_news import DEFAULT, REGISTRY, validate

ROOT = DEFAULT.parents[2]

def prepare(candidate: Path, output: Path, confirmed: bool):
    if not confirmed:
        raise ValueError("explicit review confirmation required")
    output = output.resolve()
    if output == ROOT or ROOT in output.parents or output.exists():
        raise ValueError("output must be a new directory outside the project")
    raw = candidate.read_bytes()
    if len(raw) > 8_000_000:
        raise ValueError("candidate too large")
    data = json.loads(raw.decode("utf-8-sig"))
    if validate(data):
        raise ValueError("invalid candidate")
    registry = json.loads(REGISTRY.read_text(encoding="utf-8-sig"))
    allowed = {s["id"] for s in registry["sources"]
               if s.get("ingestion_enabled") is True and s.get("link_permission_status") != "pending"}
    data["articles"] = [a for a in data["articles"] if a["source_id"] in allowed]
    ids = {a["id"] for a in data["articles"]}
    for edition in data.get("editions", []) + data.get("publication_editions", []):
        edition["article_ids"] = [i for i in edition["article_ids"] if i in ids]
    data["category_counts"] = {}
    for a in data["articles"]:
        c = a["category"]
        data["category_counts"][c] = data["category_counts"].get(c, 0) + 1
    if validate(data):
        raise ValueError("filtered candidate invalid")
    payload = (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode()
    manifest = {"schema_version": 1, "prepared_at": datetime.now(timezone.utc).isoformat(),
                "baseline_sha256": sha256(DEFAULT.read_bytes()).hexdigest(),
                "candidate_sha256": sha256(raw).hexdigest(),
                "release_sha256": sha256(payload).hexdigest(),
                "article_count": len(data["articles"]), "publication": "manual_approval_required"}
    output.mkdir(parents=True, exist_ok=False)
    (output / "udyam-times.json").write_bytes(payload)
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--candidate", type=Path, default=DEFAULT)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--confirm-review", action="store_true")
    args = p.parse_args()
    try:
        manifest = prepare(args.candidate, args.output, args.confirm_review)
    except (ValueError, OSError) as exc:
        raise SystemExit(str(exc)) from exc
    print("Local release bundle prepared:", manifest["release_sha256"])

if __name__ == "__main__":
    main()
