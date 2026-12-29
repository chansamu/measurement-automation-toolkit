from typing import Protocol

from measurement_toolkit.models import MeasurementReading


class MeasurementDevice(Protocol):

    def connect(self) -> None:
        ...

    def disconnect(self) -> None:
        ...
    def read_measurement(self, session_id: str) -> MeasurementReading:
        ...
