from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class DeviceStatus(Enum):
    DISCONNECTED = "disconnected"
    CONNECTED = "connected"
    MEASURING = "measuring"
    ERROR = "error"


@dataclass
class MeasurementReading:
    reading_id: int
    session_id: str
    timestamp: datetime
    temperature: float
    pressure: float
    intensity: float


@dataclass
class MeasurementSession:
    session_id: str
    started_at: datetime
    ended_at: datetime | None = None
