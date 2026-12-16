"""Report potential secrets by file and rule only. Never print matched content."""
import os
from pathlib import Path
import re
from urllib.parse import urlsplit, unquote

from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[1]
SKIP = {".git", ".venv", "node_modules", "__pycache__", ".pytest_cache", "backups",
        "work", ".news-work", ".weather-work", "news-release", "weather-release"}
RULES = {
    "google-api-key": re.compile(r"AIza[0-9A-Za-z_-]{35}"),
    "github-token": re.compile(r"(?:gh[pousr]_|github_pat_)[A-Za-z0-9_]{25,}"),
    "private-key": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "jwt": re.compile(r"eyJ[A-Za-z0-9_-]{12,}\.eyJ[A-Za-z0-9_-]{12,}\.[A-Za-z0-9_-]{16,}"),
    "credential-url": re.compile(r"postgres(?:ql)?(?:\+psycopg)?://[^\s:/@]+:([^\s@/]+)@", re.I),
}
PLACEHOLDERS = ("replace-with-", "placeholder", "password", "runtime", "test-only", "example")
secrets = set()
passwords = set()
for file in (ROOT / ".env", ROOT / "backend/.env"):
    if file.is_file():
        values = dotenv_values(file)
        for key in ("SECRET_KEY", "GEMINI_API_KEY"):
            value = values.get(key)
            if value and len(value) >= 8:
                secrets.add(value)
        try:
            password = urlsplit(values.get("DATABASE_URL") or "").password
            if password and len(unquote(password)) >= 8:
                passwords.add(unquote(password))
        except ValueError:
            pass

findings = []
for parent, dirs, files in os.walk(ROOT, followlinks=False):
    dirs[:] = [d for d in dirs if d not in SKIP and not (Path(parent) / d).is_symlink()]
    for name in files:
        file = Path(parent) / name
        if file.is_symlink() or name == ".env" or (name.startswith(".env.") and not name.endswith(".example")):
            continue
        if file.suffix.lower() not in {".py", ".js", ".cjs", ".json", ".md", ".html", ".yml", ".yaml",
                                       ".ini", ".txt", ".lock", ".sh", ".example", ".css"}:
            continue
        try:
            lines = file.read_text(encoding="utf-8-sig").splitlines()
        except (UnicodeError, OSError):
            continue
        for number, line in enumerate(lines, 1):
            rules = [label for label, pattern in RULES.items() if pattern.search(line)]
            if any(re.search(r"(?<![A-Za-z0-9])" + re.escape(value) + r"(?![A-Za-z0-9])", line) for value in passwords):
                rules.append("matches-local-db-password")
            if any(value in line for value in secrets):
                rules.append("matches-local-secret")
            for rule in rules:
                if rule == "credential-url" and any(p in line.lower() for p in PLACEHOLDERS):
                    continue
                findings.append((str(file.relative_to(ROOT)), number, rule))
for path, number, rule in findings:
    print(f"{path}:{number}: {rule}")
print("Potential findings:", len(findings), "(values redacted; review manually)")
raise SystemExit(1 if findings else 0)
