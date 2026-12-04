# HealthTrack

A small web app where patients log symptoms (description + severity 1-10), see them in a table, and view an average-severity line chart for the last 30 days.

**Stack:** Python 3.10+, FastAPI, SQLite (stdlib `sqlite3`), vanilla JS front end (no build step).

## Run
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\\Scripts\\activate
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
- **Front end:** `app/static/` - form, table (latest at bottom), network/server error messages, client-side validation.
- **Chart:** inline SVG line chart of daily average severity over 30 days (no external libraries).

## Key decisions
- SQLite + stdlib: zero setup, easy to review; all SQL is parameterized (injection test included).
- No login: `patient_id` is a plain identifier, as the brief specifies. Production would need auth so patients only see their own data.
- Front end renders with `textContent`, never `innerHTML` with user data, to avoid XSS.
- Timestamps stored in UTC ISO-8601, displayed in the viewer's local time.
- Trend is grouped by UTC day.

## AI usage
- **Tool:** Claude (Anthropic) was used to generate the initial scaffold, including the API, data layer, front end, tests, and this README.
- **How AI was used:** I reviewed the generated project and documentation for consistency with the stated requirements. AI-generated output should be treated as a starting point, not as proof that the application works.
- **Verification status:** The repository was reviewed through GitHub, but I did not run `pytest -q`, launch the app, exercise the form/table/chart, or stop the server in this editing session. Those checks must be run locally before submission; do not claim they passed until you have observed the results.
- **Manual checks to complete before recording the demo:**
  1. Run `pytest -q` and confirm the test summary reports all tests passing.
  2. Start the app and submit a valid symptom; confirm it appears in the table and the trend chart updates.
  3. Try an empty description and severity values `0` and `11`; confirm the UI rejects them with a clear message.
  4. Stop the server while the page is open and trigger a request; confirm a readable network/server error appears.
  5. Review the code and document one genuine change you made, including the file and reason, if you make a code change during your review.
