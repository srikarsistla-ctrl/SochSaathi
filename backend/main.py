import json
import os
import secrets
import sqlite3
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, Header, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .providers import enrich, router
from .tutor import QUESTIONS, analyze

app = FastAPI(title="SochSaathi")
app.include_router(router)


class Speech(BaseModel):
    question_id: int = Field(ge=1, le=5)
    stage: Literal["main", "check", "followup"] = "main"
    transcript: str = Field(max_length=1600)
    confidence: float | None = Field(default=None, ge=0, le=1)


class Record(BaseModel):
    question_id: int = Field(ge=1, le=5)
    explanation: str = Field(max_length=1600)
    english: str = Field(max_length=2000)
    tag: Literal["CORRECT", "GUESS", "BIGGER_DENOMINATOR", "ADD_ACROSS", "UNCLEAR"]
    followup: str = Field("", max_length=1600)
    check: str = Field("", max_length=1600)
    passed: bool | None = None


class Session(BaseModel):
    id: str = Field(min_length=16, max_length=80)
    rows: list[Record] = Field(min_length=1, max_length=5)


def database():
    path = Path(os.getenv("SESSION_DB", "data/sessions.sqlite"))
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE IF NOT EXISTS sessions (id TEXT PRIMARY KEY, created TEXT DEFAULT CURRENT_TIMESTAMP, rows TEXT)")
    return conn


@app.get("/api/questions")
def questions():
    return QUESTIONS


@app.post("/api/analyze")
async def assessment(speech: Speech):
    result = analyze(speech.question_id, speech.stage, speech.transcript, speech.confidence)
    question = QUESTIONS[speech.question_id - 1]
    if speech.stage == "check":
        question = question["check"]
    if result["action"] == "confirm":
        return await enrich(result, speech.transcript, question)
    return result


@app.post("/api/sessions")
def save(session: Session):
    rows = [dict(row) for row in session.rows]
    with database() as conn:
        conn.execute("""INSERT INTO sessions(id,rows) VALUES (?,?)
            ON CONFLICT(id) DO UPDATE SET rows=excluded.rows
            WHERE json_array_length(excluded.rows)>=json_array_length(sessions.rows)""",
                     (session.id, json.dumps(rows, ensure_ascii=False)))
    return {"saved": True}


@app.get("/api/sessions")
def sessions(x_teacher_pin: str = Header("")):
    if not secrets.compare_digest(x_teacher_pin.encode(), os.getenv("TEACHER_PIN", "1234").encode()):
        raise HTTPException(403, "Check the teacher PIN.")
    with database() as conn:
        return [{"id": key, "created": date, "rows": json.loads(rows)}
                for key, date, rows in conn.execute("SELECT id,created,rows FROM sessions ORDER BY created DESC, rowid DESC LIMIT 100")]


app.mount("/", StaticFiles(directory=Path(__file__).resolve().parents[1] / "frontend", html=True), name="practice")
