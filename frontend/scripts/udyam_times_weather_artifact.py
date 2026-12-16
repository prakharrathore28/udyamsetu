"""Retain validated forecast data without publishing or changing market observations."""
import argparse
import io
import json
import os
from pathlib import Path
import zipfile

from activate_udyam_times_market import SNAPSHOT
from validate_udyam_times_market import validate
from udyam_times_artifact import ROOT, gh, digest

WORK = ROOT / ".weather-work"
RELEASE = ROOT / "weather-release"
NAME = "udyam-times-weather-validated"
LIMIT = 1_000_000


def read_snapshot():
    value = json.loads(SNAPSHOT.read_text(encoding="utf-8-sig"))
    validate(value)
    return value


def restore_archive(raw, baseline):
    if len(raw) > LIMIT:
        raise ValueError("oversized archive")
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        if set(archive.namelist()) != {"weather.json", "base-sha256.txt"}:
            raise ValueError("unexpected archive members")
        if any(item.file_size > LIMIT for item in archive.infolist()):
            raise ValueError("oversized member")
        if archive.read("base-sha256.txt").decode("ascii").strip() != baseline:
            return False
        weather = json.loads(archive.read("weather.json").decode("utf-8"))
    snapshot = read_snapshot()
    snapshot["weather"] = weather
    validate(snapshot)
    temp = SNAPSHOT.with_suffix(".tmp")
    temp.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    temp.replace(SNAPSHOT)
    return True


def restore():
    read_snapshot()
    WORK.mkdir(exist_ok=True)
    base = digest(SNAPSHOT)
    (WORK / "base-sha256.txt").write_text(base + "\n", encoding="ascii")
    from urllib.parse import quote
    repo, branch = os.environ["GITHUB_REPOSITORY"], os.environ["GITHUB_REF_NAME"]
    runs = json.loads(gh(f"repos/{repo}/actions/workflows/udyam-times-update.yml/runs"
                         f"?branch={quote(branch, safe='')}&status=completed&per_page=20"))
    for run in runs.get("workflow_runs", []):
        if run.get("head_branch") != branch or str(run["id"]) == os.environ.get("GITHUB_RUN_ID"):
            continue
        artifacts = json.loads(gh(f"repos/{repo}/actions/runs/{run['id']}/artifacts"))
        for artifact in artifacts.get("artifacts", []):
            if artifact.get("name") == NAME and not artifact.get("expired"):
                if artifact.get("size_in_bytes", LIMIT + 1) > LIMIT:
                    raise ValueError("oversized artifact")
                restore_archive(gh(f"repos/{repo}/actions/artifacts/{artifact['id']}/zip"), base)
                return


def stage():
    weather = read_snapshot()["weather"]
    RELEASE.mkdir(exist_ok=True)
    (RELEASE / "weather.json").write_text(json.dumps(weather, ensure_ascii=False, allow_nan=False), encoding="utf-8")
    (RELEASE / "base-sha256.txt").write_text((WORK / "base-sha256.txt").read_text(encoding="ascii"), encoding="ascii")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("operation", choices=("restore", "stage"))
    args = parser.parse_args()
    try:
        restore() if args.operation == "restore" else stage()
    except (OSError, ValueError, KeyError, zipfile.BadZipFile):
        raise SystemExit("Weather artifact operation failed; no unvalidated data published")
