# Udyam Setu API integration foundation

Project root: `C:\Users\LENOVO\Documents\UdyamSetu`.

The standalone page is `frontend.html.html` on disk. Windows Explorer may display it as `frontend.html` when “File name extensions” is hidden. The API helper is `frontend\api-client.js`, loaded by the page through `<script src="./frontend/api-client.js"></script>`.

## Start the backend

In a PowerShell window:

```powershell
cd C:\Users\LENOVO\Documents\UdyamSetu\backend
.\.venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

The shared client retains a loopback-only fallback for development. On the configured port 3001 page it uses `http://127.0.0.1:8001/api/v1`. `GET /api/v1/health` checks FastAPI reachability; `GET /api/v1/health/db` additionally checks PostgreSQL.

## Serve the frontend

In a second PowerShell window:

```powershell
cd C:\Users\LENOVO\Documents\UdyamSetu
python .\frontend\serve_frontend.py --port 3001
```

Open `http://127.0.0.1:3001/frontend.html.html` (or `/frontend.html`). The local server serves the page and allowlisted JavaScript assets, including `frontend/api-client.js` and `frontend/auth.js`; it does not expose backend files such as `.env`.

On this local origin, the HTML configures the API client to use `http://127.0.0.1:8001/api/v1`. The backend must allow the exact origin `http://127.0.0.1:3001` in `CORS_ORIGINS`. Opening the HTML with `file://` produces a `null` origin and is not supported by the configured allowlist.

The client keeps a loopback fallback for local development. A non-local site must configure its deployed API URL before loading `api-client.js`; without it, the client fails closed instead of sending requests to the visitor's own localhost. No production API URL is configured in this project yet.

### Production API configuration

The standalone HTML runs in the browser and cannot read a host's process environment directly. Configure this deployment environment variable on the frontend host or release pipeline:

```text
UDYAM_API_BASE_URL=https://<your-production-api-host>/api/v1
```

The deployment adapter must safely inject its value as `window.UDYAM_API_CONFIG.baseUrl` in a script before `frontend/api-client.js` loads. The generated runtime config must have this shape (replace the placeholder only with the actual API origin supplied for the deployment):

```html
<script>
  window.UDYAM_API_CONFIG = {
    ...(window.UDYAM_API_CONFIG || {}),
    baseUrl: "https://<your-production-api-host>/api/v1"
  };
</script>
<script src="./frontend/api-client.js"></script>
```

Do not commit a deployment-specific URL or credentials into shared source. Keep the local `http://127.0.0.1:3001` to `http://127.0.0.1:8001/api/v1` configuration unchanged. Configure the backend's `CORS_ORIGINS` with the exact deployed frontend origin. Deployment remains blocked until the real production API URL and frontend origin are supplied and verified.

### Tailwind production status

`frontend.html.html` currently loads Tailwind from `https://cdn.tailwindcss.com?plugins=forms,container-queries`. The CDN emits Tailwind's development-use warning and is not a production CSS delivery strategy. It was left in place to preserve the existing standalone page and because no Tailwind CLI build/dependency change was approved for this audit. Before deployment, approve and add a pinned Tailwind 3 CLI build with the forms and container-queries plugins, scan `frontend.html.html` and `frontend/**/*.js`, emit a local generated stylesheet, and replace only the CDN script with that stylesheet. Keep the page standalone HTML/JS; no framework conversion is needed. Verify visual parity and frontend tests after that change.

## Use the API client

```javascript
const health = await UdyamAPI.checkHealth();
if (health.reachable) {
  console.log(health.response.data.status); // "ok"
} else {
  console.error(health.category, health.error.message);
}
```

`UdyamAPI` supports `get`, `post`, `postForm`, `put`, `patch`, `delete`, and generic `request`. JSON bodies are serialized automatically; `postForm` sends OAuth2 form-encoded requests. Successful backend envelopes are returned as received. Errors reject with `UdyamAPI.APIError`, including status, code, category, and validation details where present. Network failures, timeouts, 401, 403, 422, and 500-series errors are distinguished; failures never return fabricated successful data.

Protected requests use the authentication integration's in-memory token provider:

```javascript
await UdyamAPI.get("users/me");
```

## Authentication and profile

The account panel uses the existing backend routes and schemas:

- `POST /api/v1/auth/register` with JSON registration fields. Registration does not log the user in.
- `POST /api/v1/auth/login` as OAuth2 form data (`username` contains the email, plus `password`).
- `GET /api/v1/users/me` to load the authenticated profile.
- `PUT /api/v1/users/me` to update the supported name and phone fields.
- `PATCH /api/v1/users/me/language` to save a preferred language.

The bearer token is held only in JavaScript memory for the page session and cleared on logout, expiry, or an authenticated 401. The backend has no token revocation/logout route, so client logout clears this page's token but cannot invalidate an already-issued token server-side; it remains usable until its configured expiry. A standalone HTML client also cannot protect a token from same-origin script injection (XSS). Use HTTPS and a restrictive content-security policy when deploying beyond localhost, and avoid serving this prototype for sensitive production use without a server-managed session design.

## Troubleshooting

- Visit `http://127.0.0.1:8001/api/v1/health` to check FastAPI, and `http://127.0.0.1:8001/api/v1/health/db` to check PostgreSQL readiness.
- Serve the page with `serve_frontend.py` on port 3001; do not open it using `file://`.
- If the browser reports CORS, confirm the frontend origin matches one of the exact `CORS_ORIGINS` values and restart FastAPI after changing backend `.env`.
- A 503 from `/health/db` means the API is reachable but PostgreSQL is unavailable.
