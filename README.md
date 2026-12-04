# HealthTrack

A small web app where patients log symptoms (description + severity 1-10), see them in a table, and view an average-severity line chart for the last 30 days.

**Stack:** Python 3.10+, FastAPI, SQLite (stdlib `sqlite3`), vanilla JS front end (no build step).

## Run
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
# open http://127.0.0.1:8000   (API docs: /docs)
```
## Test
```bash
pytest -q
```

## API
| Method | Path | Purpose |
|---|---|---|
| POST | `/api/symptoms` | `{patient_id, description, severity}` -> 201 + success message, or 422 with a clear error |
| GET | `/api/patients/{id}/symptoms` | All logs, ascending by timestamp |
| GET | `/api/patients/{id}/trend?days=30` | Daily average severity (chart data) |

## Requirement mapping
- **Data model:** `symptom_logs` table in `app/db.py` (patient_id, description, severity, UTC timestamp at microsecond precision so entries get unique timestamps). DB-level `CHECK` constraints back up API validation.
- **Validation:** Pydantic validators in `app/main.py` reject empty/whitespace descriptions, severity outside 1-10, non-integer severity, and malformed patient IDs.
- **Sorted retrieval:** `ORDER BY timestamp ASC, id ASC`.
- **Front end:** `app/static/` — form, table (latest at bottom), network/server error messages, client-side validation.
- **Chart:** inline SVG line chart of daily average severity over 30 days (no external libraries).

## Key decisions
- SQLite + stdlib: zero setup, easy to review; all SQL is parameterized (injection test included).
- No login: `patient_id` is a plain identifier, as the brief specifies. Production would need auth so patients only see their own data.
- Front end renders with `textContent`, never `innerHTML` with user data, to avoid XSS.
- Timestamps stored in UTC ISO-8601, displayed in the viewer's local time.
- Trend is grouped by UTC day.

## AI usage
- **Tool:** Claude (Anthropic) generated the initial scaffold: API, data layer, front end, tests, and this README.
- **What I verified/changed:** *(edit this before submitting — e.g. ran the tests, tried invalid inputs in the UI, tested with the server stopped to see the error message, changed X.)*
