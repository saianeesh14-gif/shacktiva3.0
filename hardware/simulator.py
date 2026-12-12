
import math
import random
import time
import requests

from datetime import datetime, timezone
from shacktivabackend.schemas import Telemetry

API_URL = "http://127.0.0.1:8000/telemetry"


class TelemetrySimulator:

    def __init__(self):
        self.start_time = time.time()

    def generate(self):
        elapsed = time.time() - self.start_time

        speed = 45 + 20 * math.sin(elapsed / 8)
        rpm = 2500 + speed * 65 + random.uniform(-150, 150)

        return Telemetry(
            timestamp=datetime.now(timezone.utc),
            source="simulator",
            rpm=max(0, rpm),
            speed=max(0, speed),

            latitude=12.9716 + random.uniform(-0.001, 0.001),
            longitude=77.5946 + random.uniform(-0.001, 0.001),

            acceleration_x=random.uniform(-1.5, 1.5),
            acceleration_y=random.uniform(-1.5, 1.5),
            acceleration_z=9.81 + random.uniform(-0.5, 0.5),

            gyro_x=random.uniform(-5, 5),
            gyro_y=random.uniform(-5, 5),
            gyro_z=random.uniform(-5, 5),

            temperature=32 + random.uniform(-2, 2)
        )


if __name__ == "__main__":

    simulator = TelemetrySimulator()

    print("SHAKTIVA 3.0 - LIVE TELEMETRY")
    print("-" * 40)

    for i in range(30):

        reading = simulator.generate()

        try:
            response = requests.post(
                API_URL,
                json=reading.model_dump(mode="json"),
                timeout=5
            )

            response.raise_for_status()

            print(
                f"Reading {i + 1}: "
                f"RPM={reading.rpm:.0f} | "
                f"Speed={reading.speed:.1f} km/h | "
                f"API={response.status_code}"
            )

        except requests.RequestException as error:
            print("Transmission failed:", error)

        time.sleep(1)
