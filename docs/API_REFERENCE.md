# API Reference

The application is local-first. JSON endpoints currently include:

| Method | Path | Behavior |
| --- | --- | --- |
| GET | `/health` | Executes `SELECT 1`; returns JSON status and HTTP 503 on database failure. |
| POST | `/api/categorize` | Accepts JSON description and optional transaction type; returns an AI category suggestion or a JSON error. CSRF protection applies. |
| GET | `/api/totals` | Parses finance filters and returns aggregates plus date bounds. Invalid filters return JSON HTTP 400. |
| POST | `/analytics/ask` | Finance-only natural-language question using backend-calculated aggregates; CSRF protection applies. |

Personal OS domain operations currently use HTML form routes under `/goals`, `/projects`, `/tasks`, `/journal`, and `/ideas`; a versioned public JSON API has not been implemented.
