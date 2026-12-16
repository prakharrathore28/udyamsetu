"""Serve only the existing frontend's explicit public file allowlist in production."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse

ROOT = Path(__file__).resolve().parents[2]


def frontend_routes(app: FastAPI) -> str:
    spec = spec_from_file_location("udyam_frontend_server", ROOT / "frontend/serve_frontend.py")
    if spec is None or spec.loader is None:
        raise RuntimeError("Frontend route configuration is unavailable")
    routes = module_from_spec(spec)
    spec.loader.exec_module(routes)
    policy = routes.build_content_security_policy(ROOT / "frontend.html.html")

    def serve(request: Request):
        path = request.url.path
        item = routes.FRONTEND_FILES.get(path) or routes.resolve_static_asset(path)
        if not item or not item[0].is_file():
            raise HTTPException(status_code=404, detail="Not found")
        file, media_type = item
        cache = "no-cache" if file.suffix.lower() in {".html", ".json", ".js"} else "public, max-age=3600"
        return FileResponse(file, media_type=media_type, headers={"Cache-Control": cache})

    for path in routes.FRONTEND_FILES:
        app.add_api_route(path, serve, methods=["GET", "HEAD"], include_in_schema=False)
    for prefix in routes.ASSET_URL_PREFIXES:
        app.add_api_route(prefix + "{asset_path:path}", serve, methods=["GET", "HEAD"], include_in_schema=False)
    return policy
