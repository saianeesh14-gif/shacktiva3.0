
from fastapi import FastAPI
from datetime import datetime, timezone
import sqlite3
import json
from pathlib import Path

from shacktivabackend.schemas import Telemetry

app = FastAPI(
    title="Shacktiva 3.0",
    description="Intelligent Motorcycle Telemetry System",
    version="3.0.0"
)

# Database location
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "shacktiva.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def initialise_database():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS telemetry (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                payload TEXT NOT NULL
            )
        """)


initialise_database()


@app.get("/")
def home():
    return {
        "project": "Shacktiva 3.0",
        "status": "online",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


@app.post("/telemetry")
def receive_telemetry(data: Telemetry):
    payload = data.model_dump(mode="json")

    with get_connection() as conn:
        conn.execute(
            "INSERT INTO telemetry (timestamp, payload) VALUES (?, ?)",
            (
                payload["timestamp"],
                json.dumps(payload)
            )
        )

    return {
        "status": "received",
        "source": payload["source"],
        "rpm": payload["rpm"],
        "speed": payload["speed"]
    }


@app.get("/telemetry/latest")
def get_latest():
    with get_connection() as conn:
        row = conn.execute(
            "SELECT payload FROM telemetry ORDER BY id DESC LIMIT 1"
        ).fetchone()

    if row is None:
        return {"message": "No telemetry received yet"}

    return json.loads(row[0])


@app.get("/telemetry/history")
def get_history():
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT payload FROM telemetry ORDER BY id ASC"
        ).fetchall()

    return [json.loads(row[0]) for row in rows]
