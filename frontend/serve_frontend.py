"""Serve only the Udyam Setu frontend files during local development."""

from __future__ import annotations

import argparse
import base64
import hashlib
import html
import mimetypes
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ASSET_ROOT = PROJECT_ROOT / "frontend" / "assets"
ASSET_URL_PREFIXES = ("/assets/", "/frontend/assets/")
ASSET_EXTENSIONS = {".css", ".jpg", ".json", ".png", ".svg"}
FRONTEND_FILES = {
    "/": (PROJECT_ROOT / "frontend.html.html", "text/html; charset=utf-8"),
    "/frontend.html": (PROJECT_ROOT / "frontend.html.html", "text/html; charset=utf-8"),
    "/frontend.html.html": (PROJECT_ROOT / "frontend.html.html", "text/html; charset=utf-8"),
    "/frontend/api-client.js": (
        PROJECT_ROOT / "frontend" / "api-client.js",
        "text/javascript; charset=utf-8",
    ),
    "/frontend/business-discovery.js": (
        PROJECT_ROOT / "frontend" / "business-discovery.js",
        "text/javascript; charset=utf-8",
    ),
    "/frontend/financial-calculators.js": (
        PROJECT_ROOT / "frontend" / "financial-calculators.js",
        "text/javascript; charset=utf-8",
    ),
    "/frontend/financial-history.js": (
        PROJECT_ROOT / "frontend" / "financial-history.js",
        "text/javascript; charset=utf-8",
    ),
    "/frontend/support.js": (
        PROJECT_ROOT / "frontend" / "support.js",
        "text/javascript; charset=utf-8",
    ),
    "/frontend/auth.js": (
        PROJECT_ROOT / "frontend" / "auth.js",
        "text/javascript; charset=utf-8",
    ),
    "/frontend/assistant.js": (
        PROJECT_ROOT / "frontend" / "assistant.js",
        "text/javascript; charset=utf-8",
    ),
    "/frontend/schemes.js": (
        PROJECT_ROOT / "frontend" / "schemes.js",
        "text/javascript; charset=utf-8",
    ),
    "/frontend/business-plans.js": (
        PROJECT_ROOT / "frontend" / "business-plans.js",
        "text/javascript; charset=utf-8",
    ),
    "/frontend/dashboard.js": (
        PROJECT_ROOT / "frontend" / "dashboard.js",
        "text/javascript; charset=utf-8",
    ),
    "/frontend/udyam-times-agri.js": (PROJECT_ROOT / "frontend" / "udyam-times-agri.js", "text/javascript; charset=utf-8"),
    "/frontend/udyam-times-localization.js": (PROJECT_ROOT / "frontend" / "udyam-times-localization.js", "text/javascript; charset=utf-8"),
    "/frontend/udyam-times-editions.js": (PROJECT_ROOT / "frontend" / "udyam-times-editions.js", "text/javascript; charset=utf-8"),
    "/frontend/udyam-times-news-policy.js": (PROJECT_ROOT / "frontend" / "udyam-times-news-policy.js", "text/javascript; charset=utf-8"),
    "/frontend/udyam-times.js": (PROJECT_ROOT / "frontend" / "udyam-times.js", "text/javascript; charset=utf-8"),
    "/frontend/csp-actions.js": (
        PROJECT_ROOT / "frontend" / "csp-actions.js",
        "text/javascript; charset=utf-8",
    ),
}

INLINE_ATTRIBUTE = re.compile(
    r"\bon(?:click|input|change|error|submit|keydown)\s*=\s*(?:\"([^\"]*)\"|'([^']*)')",
    re.IGNORECASE,
)


class InlinePolicyParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.inline_scripts: list[str] = []
        self.inline_styles: list[str] = []
        self.event_handlers: set[str] = set()
        self._active_block: str | None = None
        self._block_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        for name, value in attrs:
            if name.lower().startswith("on") and value is not None:
                self.event_handlers.add(value.strip())
        if tag == "script" and not attributes.get("src"):
            self._active_block = "script"
            self._block_parts = []
        elif tag == "style":
            self._active_block = "style"
            self._block_parts = []

    def handle_endtag(self, tag: str) -> None:
        if (tag == "script" and self._active_block == "script") or (tag == "style" and self._active_block == "style"):
            content = "".join(self._block_parts).replace("\r\n", "\n").replace("\r", "\n")
            (self.inline_scripts if self._active_block == "script" else self.inline_styles).append(content)
            self._active_block = None
            self._block_parts = []

    def handle_data(self, data: str) -> None:
        if self._active_block is not None:
            self._block_parts.append(data)


def _sha256_source(text: str) -> str:
    normalized = text.replace("\r\n", "\n").replace("\r", "\n").encode("utf-8")
    digest = base64.b64encode(hashlib.sha256(normalized).digest()).decode("ascii")
    return f"'sha256-{digest}'"


def _static_handler_sources() -> set[str]:
    sources: set[str] = set()
    files = [PROJECT_ROOT / "frontend.html.html", *sorted((PROJECT_ROOT / "frontend").glob("*.js"))]
    for file_path in files:
        source = file_path.read_text(encoding="utf-8")
        for match in INLINE_ATTRIBUTE.finditer(source):
            handler = html.unescape(match.group(1) if match.group(1) is not None else match.group(2) or "").strip()
            # Interpolated handler source must be rendered as a data-action and bound by local JS.
            if handler and "${" not in handler:
                sources.add(handler)
    return sources


def build_content_security_policy(html_path: Path, connect_origins: tuple[str, ...] = ()) -> str:
    parser = InlinePolicyParser()
    parser.feed(html_path.read_text(encoding="utf-8"))
    script_hashes = {_sha256_source(script) for script in parser.inline_scripts if script.strip()}
    style_hashes = {_sha256_source(style) for style in parser.inline_styles if style.strip()}
    handler_hashes = {_sha256_source(handler) for handler in (parser.event_handlers | _static_handler_sources()) if handler}
    scripts = " ".join(["'self'", "'unsafe-hashes'", *sorted(script_hashes), *sorted(handler_hashes)])
    attrs = " ".join(["'unsafe-hashes'", *sorted(handler_hashes)])
    styles = " ".join(["'self'", "https://fonts.googleapis.com", *sorted(style_hashes)])
    connects = " ".join(["'self'", *connect_origins])
    return "; ".join((
        "default-src 'self'",
        f"script-src {scripts}",
        f"script-src-attr {attrs}",
        f"style-src {styles}",
        "style-src-attr 'none'",
        "font-src 'self' data: https://fonts.gstatic.com",
        "img-src 'self' data: https://upload.wikimedia.org",
        f"connect-src {connects}",
        "object-src 'none'",
        "base-uri 'self'",
        "form-action 'self'",
        "frame-ancestors 'none'",
    ))


def configured_connect_origins(raw: str | None = None) -> tuple[str, ...]:
    value = os.environ.get("UDYAM_CSP_CONNECT_ORIGINS", "") if raw is None else raw
    origins = tuple(origin.strip() for origin in value.split(",") if origin.strip())
    for origin in origins:
        parsed = urlsplit(origin)
        if origin == "*" or parsed.scheme != "https" or not parsed.hostname or origin != f"https://{parsed.netloc}" or parsed.query or parsed.fragment:
            raise ValueError("CSP connect origins must be exact HTTPS origins without paths or wildcards")
    return origins


def resolve_static_asset(request_path: str) -> tuple[Path, str] | None:
    """Resolve allowed static frontend assets under the asset root only."""
    prefix = next((candidate for candidate in ASSET_URL_PREFIXES if request_path.startswith(candidate)), None)
    if prefix is None:
        return None

    asset_name = request_path[len(prefix):]
    file_path = (ASSET_ROOT / asset_name).resolve()
    try:
        file_path.relative_to(ASSET_ROOT.resolve())
    except ValueError:
        return None
    if file_path.suffix.lower() not in ASSET_EXTENSIONS:
        return None
    content_type = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
    return file_path, content_type


class FrontendHandler(BaseHTTPRequestHandler):
    production_mode = False
    connect_origins: tuple[str, ...] = ()

    def do_GET(self) -> None:
        self._send_asset(include_body=True)

    def do_HEAD(self) -> None:
        self._send_asset(include_body=False)

    def _send_asset(self, *, include_body: bool) -> None:
        request_path = urlsplit(self.path).path
        asset = FRONTEND_FILES.get(request_path)
        cache_control = "no-store"
        if asset is not None:
            file_path, content_type = asset
        else:
            resolved_asset = resolve_static_asset(request_path)
            if resolved_asset is None:
                self.send_error(404)
                return
            file_path, content_type = resolved_asset
            cache_control = "public, max-age=86400"

        try:
            contents = file_path.read_bytes()
        except OSError:
            self.send_error(404)
            return

        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(contents)))
        self.send_header("Cache-Control", cache_control)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        self.send_header("X-Frame-Options", "DENY")
        if self.production_mode:
            self.send_header("Permissions-Policy", "camera=(), geolocation=(), microphone=()")
            self.send_header("Cross-Origin-Opener-Policy", "same-origin")
            self.send_header("X-Permitted-Cross-Domain-Policies", "none")
            if content_type.startswith("text/html"):
                self.send_header("Content-Security-Policy", build_content_security_policy(file_path, self.connect_origins))
            if self.headers.get("X-Forwarded-Proto", "").split(",", 1)[0].strip().lower() == "https":
                self.send_header("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
        self.end_headers()
        if include_body:
            self.wfile.write(contents)

    def log_message(self, format: str, *args: object) -> None:
        # Avoid logging query strings or request headers during local development.
        super().log_message("Frontend asset request completed")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=3000)
    parser.add_argument("--production", action="store_true", help="Add production security headers; terminate HTTPS at a trusted reverse proxy.")
    args = parser.parse_args()

    try:
        connect_origins = configured_connect_origins()
    except ValueError as exc:
        parser.error(str(exc))
    handler = type("ConfiguredFrontendHandler", (FrontendHandler,), {
        "production_mode": args.production,
        "connect_origins": connect_origins,
    })
    server = ThreadingHTTPServer(("127.0.0.1", args.port), handler)
    print(f"Frontend server: http://127.0.0.1:{args.port}/frontend.html")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
