import importlib.util
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SERVER_MODULE = ROOT / "frontend" / "serve_frontend.py"
SPEC = importlib.util.spec_from_file_location("serve_frontend", SERVER_MODULE)
assert SPEC is not None and SPEC.loader is not None
serve_frontend = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(serve_frontend)


def test_assets_alias_resolves_existing_catalog_svg():
    resolved = serve_frontend.resolve_static_asset("/assets/business-catalog-images/food-cart.svg")
    assert resolved is not None
    file_path, content_type = resolved
    assert file_path == ROOT / "frontend" / "assets" / "business-catalog-images" / "food-cart.svg"
    assert content_type == "image/svg+xml"


def test_assets_alias_resolves_standalone_catalog_jpeg():
    resolved = serve_frontend.resolve_static_asset("/assets/business-catalog-images/food-cart.jpg")
    assert resolved is not None
    file_path, content_type = resolved
    assert file_path == ROOT / "frontend" / "assets" / "business-catalog-images" / "food-cart.jpg"
    assert content_type == "image/jpeg"


def test_legacy_frontend_assets_prefix_remains_supported():
    resolved = serve_frontend.resolve_static_asset("/frontend/assets/business-catalog-images/food-cart.svg")
    assert resolved is not None
    assert resolved[0].name == "food-cart.svg"


def test_support_script_is_mapped_by_the_frontend_server():
    path, content_type = serve_frontend.FRONTEND_FILES["/frontend/support.js"]
    assert path == ROOT / "frontend" / "support.js"
    assert path.is_file()
    assert content_type.startswith("text/javascript")


def test_asset_route_rejects_traversal_and_non_image_files():
    assert serve_frontend.resolve_static_asset("/assets/../../backend/.env") is None
    assert serve_frontend.resolve_static_asset("/assets/../business-discovery.js") is None
    assert serve_frontend.resolve_static_asset("/assets/business-catalog-images/food-cart.py") is None


def test_production_csp_uses_local_assets_and_no_unsafe_inline():
    policy = serve_frontend.build_content_security_policy(ROOT / "frontend.html.html")
    assert "default-src 'self'" in policy
    assert "style-src-attr 'none'" in policy
    assert "script-src-attr 'unsafe-hashes'" in policy
    assert "'unsafe-inline'" not in policy
    assert "https://cdn.tailwindcss.com" not in policy
    assert "https://fonts.googleapis.com" in policy


def test_csp_connect_origin_requires_exact_https_origin():
    assert serve_frontend.configured_connect_origins("https://api.example.test") == ("https://api.example.test",)
    for invalid in ("*", "http://api.example.test", "https://api.example.test/path", "https://api.example.test/?x=1"):
        try:
            serve_frontend.configured_connect_origins(invalid)
        except ValueError:
            pass
        else:
            raise AssertionError(f"invalid CSP origin was accepted: {invalid}")


def test_generated_production_stylesheet_is_served_locally():
    resolved = serve_frontend.resolve_static_asset("/assets/udyam.css")
    assert resolved is not None
    path, content_type = resolved
    assert path.is_file()
    assert content_type == "text/css"

def test_times_static_json_and_script_are_served_from_project_assets():
    json_asset = serve_frontend.resolve_static_asset("/assets/udyam-times.json")
    assert json_asset is not None
    assert json_asset[0] == ROOT / "frontend" / "assets" / "udyam-times.json"
    assert json_asset[1] == "application/json"
    script_path, content_type = serve_frontend.FRONTEND_FILES["/frontend/udyam-times.js"]
    assert script_path == ROOT / "frontend" / "udyam-times.js"
    assert script_path.is_file()
    assert content_type.startswith("text/javascript")
