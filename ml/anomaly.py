import sqlite3
import json
import statistics

from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "database" / "shacktiva.db"


def detect_anomalies():
    conn = sqlite3.connect(DB_PATH)

    rows = conn.execute(
        "SELECT payload FROM telemetry ORDER BY rowid"
    ).fetchall()

    conn.close()

    readings = [json.loads(row[0]) for row in rows]

    if len(readings) < 10:
        return ["Not enough data"]

    alerts = []

    for field in ["rpm", "speed", "temperature"]:
        values = [float(r[field]) for r in readings if field in r]

        median = statistics.median(values)
        deviations = [abs(v - median) for v in values]
        mad = statistics.median(deviations)

        if mad == 0:
            continue

        for reading in readings:
            value = float(reading.get(field, median))

            if abs(value - median) / (1.4826 * mad) > 3.5:
                alerts.append({
                    "timestamp": reading.get("timestamp", "Unknown"),
                    "parameter": field,
                    "value": value,
                    "median": median,
                    "alert": "Unusual reading detected"
                })

    return alerts


if __name__ == "__main__":
    print(detect_anomalies())