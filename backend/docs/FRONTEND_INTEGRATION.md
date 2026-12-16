# Udyam Setu Frontend Integration

## Connection and authentication

- Local base URL: `http://127.0.0.1:8000`
- API prefix: `/api/v1`
- OpenAPI / Swagger UI: `/docs` (development only)
- Liveness: `GET /api/v1/health`
- Database readiness: `GET /api/v1/health/db` (200 means `SELECT 1` succeeded; 503 means the API cannot use its configured database)

The backend issues a 30-minute JWT access token by default. Send it as `Authorization: Bearer <access_token>` on protected requests. There is no refresh-token endpoint. Keep the token in memory when practical; on mobile use platform secure storage if persistence is required. Avoid browser `localStorage` where possible because JavaScript running after an XSS can read it. The API currently uses bearer tokens rather than an HttpOnly session cookie.

Registration and login are public. Login uses OAuth2 password form encoding (`application/x-www-form-urlencoded`) with the email in the `username` field and returns `access_token`, `token_type`, and `expires_in`. The response is marked `Cache-Control: no-store`.

## Endpoint map

| Frontend page / feature | Method and endpoint | Authentication | Notes |
| --- | --- | --- | --- |
| Dashboard | `GET /api/v1/health`, `GET /api/v1/users/me`, `GET /api/v1/businesses/saved` | Profile and saved list require bearer token | No dashboard summary or saved financial-calculation history endpoint exists; compose available data client-side. |
| Business discovery | `GET /api/v1/business-categories`, `GET /api/v1/businesses` | Public | Catalog supports `category`, `search`, `min_investment`, `max_investment`, `limit`, and `offset`. Estimates are indicative. |
| Business details | `GET /api/v1/businesses/{business_id}` | Public | Use the UUID returned by the catalog. |
| Business recommendation | `POST /api/v1/businesses/recommendations` | Required | Deterministic ranking; include budget, environment, space, skills, interests, and risk tolerance. |
| Feasibility | `POST /api/v1/businesses/feasibility` | Public | Returns bounded score, breakdown, strengths, and caveats. |
| Financial calculators | `POST /api/v1/calculators/investment`, `/profit`, `/emi`, `/break-even` | Optional | Without a token the result is stateless. With a token the inputs and result are stored as a financial record. There is no history-list API. |
| Government schemes | `GET /api/v1/schemes`, `GET /api/v1/schemes/{scheme_id}` | Public | `scheme_id` may be a UUID or slug. Some rows are marked `requires_verification`. |
| Scheme recommendation | `POST /api/v1/schemes/recommend` | Public | Relevance guidance only; it never confirms eligibility or funding. |
| AI assistant | `POST /api/v1/assistant/chat` | Required | Supports `en`, `hi`, `ur`, and `mr`; defaults to the account language. The user message and selected calculation context are sent to the configured AI provider. Do not include passwords, API keys, or unnecessary personal data. |
| Business plan generator | `POST /api/v1/business-plans/generate` | Required | Saves a generated plan and returns HTTP 201. AI generation can currently return sanitized 503/504 while Gemini is having generation-service errors. |
| Saved business plans | `POST /api/v1/business-plans`, `GET /api/v1/business-plans`, `GET /api/v1/business-plans/{plan_id}`, `PUT /api/v1/business-plans/{plan_id}`, `DELETE /api/v1/business-plans/{plan_id}` | Required | All reads and mutations are owner-scoped. Manual create requires the full validated `plan_data` structure; generation returns that structure. |
| Saved businesses | `POST /api/v1/businesses/saved`, `GET /api/v1/businesses/saved`, `DELETE /api/v1/businesses/saved/{business_id}` | Required | A duplicate save returns 409. Other users cannot read or remove a saved item. |
| Profile | `GET /api/v1/users/me`, `PUT /api/v1/users/me` | Required | `PUT` accepts permitted profile fields only. |
| Language preferences | `PATCH /api/v1/users/me/language` | Required | Supported values: `en`, `hi`, `ur`, `mr`. |
| Account | `POST /api/v1/auth/register`, `/login`, `/change-password` | Register/login public; password change required | Password change requires current and new password. Existing access tokens remain valid until their expiry. |

## Request examples

Register with JSON:

```http
POST /api/v1/auth/register
Content-Type: application/json
```

```json
{
  "full_name": "Example User",
  "email": "user@example.in",
  "phone_number": "+91 98765 43210",
  "password": "A strong password supplied by the user",
  "preferred_language": "en"
}
```

Login with URL-encoded form data:

```http
POST /api/v1/auth/login
Content-Type: application/x-www-form-urlencoded
```

```text
username=user%40example.in&password=<user-password>
```

Authenticated business recommendation:

```http
POST /api/v1/businesses/recommendations
Authorization: Bearer <access_token>
Content-Type: application/json
```

```json
{
  "investment_budget": 300000,
  "environment": "rural",
  "available_space_sqm": 50,
  "skills": ["animal care", "crop planning"],
  "interests": ["dairy", "agriculture"],
  "risk_tolerance": "medium",
  "limit": 6
}
```

Investment calculator (bearer token optional):

```http
POST /api/v1/calculators/investment
Content-Type: application/json
```

```json
{
  "equipment_cost": 10000,
  "setup_cost": 5000,
  "initial_inventory": 2000,
  "license_and_registration_cost": 1000,
  "working_capital": 3000
}
```

Scheme recommendation:

```json
{
  "business_category": "food_processing",
  "state": "Maharashtra",
  "environment": "rural",
  "beneficiary_profile": ["self_help_group"]
}
```

AI assistant:

```json
{
  "message": "How can I find the first customers for a small dairy business?",
  "language": "hi"
}
```

Business plan generation:

```json
{
  "business_idea_id": "<catalog-business-uuid>",
  "target_customers": "Nearby households and small shops",
  "language": "en"
}
```

The generator accepts explicit investment and monthly financial inputs as alternatives to catalog estimates. The backend labels each financial value as user-provided, calculator-derived, or a catalog estimate and keeps AI-generated narrative separate from those values.

## Responses and errors

Most successful endpoints return an envelope:

```json
{
  "success": true,
  "data": {}
}
```

Login is the exception and returns the OAuth token object directly. Errors use:

```json
{
  "success": false,
  "error": {
    "code": "HTTP_ERROR",
    "message": "A safe explanation"
  }
}
```

Validation errors use `VALIDATION_ERROR` and safe field locations. Common statuses include 400 for incorrect current password, 401 for missing/invalid authentication, 403 for inactive accounts, 404 for missing or non-owned records, 409 for duplicates, 422 for invalid input, 429 for the process-local assistant request limit, 502 for invalid provider output, 503 for unavailable dependencies, and 504 for provider timeout. Handle unknown 5xx responses with a retry affordance and do not display internal exception details.

## Frontend readiness and known gaps

- The API and OpenAPI schema expose the routes listed above, and the automated suite covers authentication, validation, calculator behavior, ownership, scheme responses, and mocked AI behavior.
- There is no dashboard aggregation endpoint, financial-record history endpoint, refresh-token endpoint, or cookie-based session flow.
- The assistant rate limiter is in-process. Multiple worker deployments need a shared limiter or gateway policy.
- The current PostgreSQL service was unreachable during the Part 5 audit, so database readiness, live table state, and applied revision could not be confirmed in this run. Do not treat the SQLite tests as PostgreSQL verification.
- Gemini key/model metadata verification succeeded earlier, but real generation returned timeouts/server errors. Until a real response succeeds, show AI features as temporarily unavailable and preserve the API’s 503/504 behavior.
- Scheme suggestions are not government eligibility decisions. PMEGP, PMFME, and DAY-NRLM data remains marked `requires_verification`; recheck official sources before relying on current windows or documents.

Set `CORS_ORIGINS` in the backend `.env` to the exact frontend origins. For a physical device, use the development machine’s reachable LAN address instead of `127.0.0.1`. Never place `DATABASE_URL`, `SECRET_KEY`, or `GEMINI_API_KEY` in frontend configuration.
