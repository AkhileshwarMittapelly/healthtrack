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

11 tests cover: valid submission, empty/whitespace description, severity out of range and non-integer, malformed patient ID, sorted retrieval, patient isolation, SQL injection input, and trend calculation. [Adjust to match tests/ exactly.]

## Project structure

```
app/
  main.py      # FastAPI routes + Pydantic validation
  db.py        # SQLite schema and parameterized queries
  static/      # HTML, CSS, JS front end (form, table, SVG chart)
tests/         # pytest + FastAPI TestClient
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
- Validation happens on the client (fast feedback), in the API (source of truth), and in the database (`CHECK` constraints).
- No login: `patient_id` is a plain identifier, as the brief specifies.
- The front end renders with `textContent`, never `innerHTML` with user data, to avoid XSS.
- Timestamps are stored in UTC ISO-8601 and displayed in the viewer's local time.
- The trend is grouped by UTC day.

## Limitations and next steps

- No authentication: any client can read any patient ID. Production would need auth so patients only see their own data.
- The trend groups by UTC day, so entries near midnight local time may appear under a different day than the table shows. A future version could group by the patient's timezone.
- SQLite suits a demo; a production system would use a server database such as Postgres.
- Possible additions: pagination for long histories, filtering by symptom, doctor-facing export.

## AI usage

- **Tool:** Claude (Anthropic).
- **What it touched:** the initial scaffold, including the API, data layer, front end, tests, and the first draft of this README.
- **What I verified:** I ran `pytest -q` (11 passed) and started the app with uvicorn. In the browser I [confirmed the form, table and chart work; submitted an empty description and severities 0 and 11 and saw the validation errors; stopped the server and saw the network error message].
- **What I changed:** [list anything you edited, fixed, or decided yourself, or remove this line if nothing].
