"""HealthTrack API: log symptoms, list them in timestamp order, 30-day severity trend."""
import re
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, field_validator

from . import db

STATIC = Path(__file__).parent / "static"
PATIENT_RE = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
PID_MSG = "patient_id must be 1-64 chars: letters, digits, '-' or '_'"


@asynccontextmanager
async def lifespan(_: FastAPI):
    db.init_db()
    yield


app = FastAPI(title="HealthTrack", lifespan=lifespan)


def check_patient(patient_id: str) -> str:
    patient_id = patient_id.strip()
    if not PATIENT_RE.match(patient_id):
        raise HTTPException(422, PID_MSG)
    return patient_id


class SymptomIn(BaseModel):
    patient_id: str
    description: str
    severity: int

    @field_validator("patient_id")
    @classmethod
    def _pid(cls, v: str) -> str:
        v = v.strip()
        if not PATIENT_RE.match(v):
            raise ValueError(PID_MSG)
        return v

    @field_validator("description")
    @classmethod
    def _desc(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("description must not be empty")
        if len(v) > 500:
            raise ValueError("description must be at most 500 characters")
        return v

    @field_validator("severity")
    @classmethod
    def _sev(cls, v: int) -> int:
        if not 1 <= v <= 10:
            raise ValueError("severity must be between 1 and 10")
        return v


@app.post("/api/symptoms", status_code=201)
def create_symptom(entry: SymptomIn):
    log = db.add_log(entry.patient_id, entry.description, entry.severity)
    return {"message": "Symptom logged successfully", "log": log}


@app.get("/api/patients/{patient_id}/symptoms")
def list_symptoms(patient_id: str):
    return db.get_logs(check_patient(patient_id))


@app.get("/api/patients/{patient_id}/trend")
def trend(patient_id: str, days: int = 30):
    if not 1 <= days <= 365:
        raise HTTPException(422, "days must be between 1 and 365")
    return db.daily_average(check_patient(patient_id), days)


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")


app.mount("/static", StaticFiles(directory=STATIC), name="static")
