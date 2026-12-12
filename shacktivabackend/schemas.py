
from datetime import datetime, timezone
from typing import Optional

from pydantic import BaseModel, Field


class Telemetry(BaseModel):
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    source: str = "simulator"

    rpm: Optional[float] = Field(default=None, ge=0, le=15000)
    speed: float = Field(default=0, ge=0, le=300)

    latitude: Optional[float] = None
    longitude: Optional[float] = None

    acceleration_x: float = 0
    acceleration_y: float = 0
    acceleration_z: float = 0

    gyro_x: float = 0
    gyro_y: float = 0
    gyro_z: float = 0

    temperature: Optional[float] = None
