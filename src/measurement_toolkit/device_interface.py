from typing import Protocol

from measurement_toolkit.models import (
    DeviceStatus,
    MeasurementReading,
)


class MeasurementDevice(Protocol):

    status: DeviceStatus

    def connect(self) -> None:
        ...

    def disconnect(self) -> None:
        ...

    def reset(self) -> None:
        ...

    def read_measurement(self, session_id: str) -> MeasurementReading:
        ...
