"""Carry validated news snapshots between read-only GitHub Actions runs."""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import zipfile

from ingest_udyam_times import atomic_json
from validate_udyam_times_news import DEFAULT, validate
from import_udyam_times_translations import plain, numbers, LANGUAGES
from review_udyam_times_localization import release_id

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / ".news-work"
RELEASE = ROOT / "news-release"
ARTIFACT = "udyam-times-validated"
MAX_BYTES = 8_000_000
LOCALIZATION = ROOT / "frontend" / "assets" / "udyam-times-localization.json"


def gh(path: str) -> bytes:
    return subprocess.run(["gh", "api", path], check=True, capture_output=True,
                          timeout=60).stdout


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def checked(data: bytes) -> dict:
    if len(data) > MAX_BYTES:
        raise ValueError("snapshot too large")
    value = json.loads(data.decode("utf-8-sig"))
    if validate(value):
        raise ValueError("invalid snapshot")
    return value


def checked_localization(data: bytes) -> dict:
    if len(data) > MAX_BYTES:
        raise ValueError("localization snapshot too large")
    value = json.loads(data.decode("utf-8-sig"))
    if (not isinstance(value, dict) or value.get("schema_version") != 1
            or not isinstance(value.get("articles"), dict)
            or not isinstance(value.get("editorial"), dict)):
        raise ValueError("invalid localization snapshot")
    for ident, entry in value["articles"].items():
        if (not isinstance(ident, str) or not re.fullmatch(r"[a-f0-9]{24}", ident)
                or not isinstance(entry, dict) or release_id(entry.get("original_url", "")) is None
                or not plain(entry.get("original_title")) or entry.get("original_language") not in LANGUAGES
                or not isinstance(entry.get("variants", {}), dict)):
            raise ValueError("invalid official translation entry")
        for lang, variant in entry.get("variants", {}).items():
            if (lang not in LANGUAGES or lang == entry["original_language"] or not isinstance(variant, dict)
                    or variant.get("kind") != "pib_official" or not plain(variant.get("title"))
                    or release_id(variant.get("source_url", "")) != str(variant.get("release_id", ""))):
                raise ValueError("invalid official language variant")
    for source, entry in value["editorial"].items():
        if not plain(source) or not isinstance(entry, dict) or entry.get("source_language") not in LANGUAGES:
            raise ValueError("invalid machine translation source")
        if not isinstance(entry.get("translations", {}), dict):
            raise ValueError("invalid machine translation map")
        for lang, translation in entry.get("translations", {}).items():
            text = translation.get("text") if isinstance(translation, dict) else None
            if (lang not in LANGUAGES or lang == entry["source_language"] or not plain(text)
                    or numbers(source) != numbers(text) or translation.get("kind") != "machine_translation"
                    or translation.get("review_status") != "unreviewed"):
                raise ValueError("invalid machine translation")
    return value


def restore_archive(data: bytes, expected_hash: str, target: Path,
                    expected_localization_hash: str | None = None,
                    localization_target: Path | None = None) -> bool:
    if len(data) > MAX_BYTES:
        raise ValueError("artifact too large")
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        names = set(archive.namelist())
        legacy = {"udyam-times.json", "base-sha256.txt"}
        with_localization = legacy | {"udyam-times-localization.json", "base-localization-sha256.txt"}
        if names not in (legacy, with_localization):
            raise ValueError("unexpected artifact files")
        if any(info.file_size > MAX_BYTES for info in archive.infolist()):
            raise ValueError("artifact member too large")
        base = archive.read("base-sha256.txt").decode("ascii").strip()
        if base != expected_hash:
            return False
        snapshot = checked(archive.read("udyam-times.json"))
        locale = None
        if names == with_localization:
            if expected_localization_hash is None or localization_target is None:
                return False
            locale_base = archive.read("base-localization-sha256.txt").decode("ascii").strip()
            if locale_base != expected_localization_hash:
                return False
            locale = checked_localization(archive.read("udyam-times-localization.json"))
    atomic_json(target, snapshot, validate=True)
    if locale is not None and localization_target is not None:
        temporary = localization_target.with_suffix(".tmp")
        temporary.write_text(json.dumps(locale, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        temporary.replace(localization_target)
    return True


def restore():
    checked(DEFAULT.read_bytes())
    WORK.mkdir(exist_ok=True)
    base = digest(DEFAULT)
    locale_base = digest(LOCALIZATION)
    (WORK / "base-sha256.txt").write_text(base + "\n", encoding="ascii")
    (WORK / "base-localization-sha256.txt").write_text(locale_base + "\n", encoding="ascii")
    repo = os.environ["GITHUB_REPOSITORY"]
    branch = os.environ["GITHUB_REF_NAME"]
    from urllib.parse import quote
    runs = json.loads(gh(f"repos/{repo}/actions/workflows/udyam-times-update.yml/runs"
                         f"?branch={quote(branch, safe='')}&status=completed&per_page=20"))
    for run in runs.get("workflow_runs", []):
        if run.get("head_branch") != branch or str(run.get("id")) == os.environ.get("GITHUB_RUN_ID"):
            continue
        artifacts = json.loads(gh(f"repos/{repo}/actions/runs/{run['id']}/artifacts"))
        for artifact in artifacts.get("artifacts", []):
            if artifact.get("name") != ARTIFACT or artifact.get("expired"):
                continue
            if artifact.get("size_in_bytes", MAX_BYTES + 1) > MAX_BYTES:
                raise ValueError("artifact too large")
            restored = restore_archive(gh(f"repos/{repo}/actions/artifacts/{artifact['id']}/zip"), base, DEFAULT,
                                       locale_base, LOCALIZATION)
            print("Previous validated snapshot restored" if restored else "Repository snapshot changed; using reviewed baseline")
            return
    print("No retained previous snapshot; using repository baseline")


def stage():
    checked(DEFAULT.read_bytes())
    checked_localization(LOCALIZATION.read_bytes())
    RELEASE.mkdir(exist_ok=True)
    shutil.copyfile(DEFAULT, RELEASE / "udyam-times.json")
    shutil.copyfile(WORK / "base-sha256.txt", RELEASE / "base-sha256.txt")
    shutil.copyfile(LOCALIZATION, RELEASE / "udyam-times-localization.json")
    shutil.copyfile(WORK / "base-localization-sha256.txt", RELEASE / "base-localization-sha256.txt")
    print("Validated news artifact prepared")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("operation", choices=("restore", "stage"))
    args = parser.parse_args()
    try:
        restore() if args.operation == "restore" else stage()
    except (OSError, ValueError, KeyError, subprocess.SubprocessError, zipfile.BadZipFile):
        raise SystemExit("Snapshot artifact operation failed; no unvalidated data published")
