import random
from datetime import datetime

from measurement_toolkit.models import (
    DeviceStatus,
    MeasurementReading,
)
from measurement_toolkit.exceptions import (
    DeviceStateError,
    DeviceMeasurementError,
)


class SimulatedDevice:

    def __init__(self):
        self.status = DeviceStatus.DISCONNECTED
        self.reading_counter = 0
        self.simulate_failure = False

    def connect(self) -> None:
        if self.status != DeviceStatus.DISCONNECTED:
            raise DeviceStateError(
                "Device is not disconnected."
            )

        self.status = DeviceStatus.CONNECTED

    def disconnect(self) -> None:
        if self.status != DeviceStatus.CONNECTED:
            raise DeviceStateError(
                "Only a connected device can be disconnected. "
                "Reset the device first if it is in an error state."
            )

        self.status = DeviceStatus.DISCONNECTED

    def reset(self) -> None:
        if self.status != DeviceStatus.ERROR:
            raise DeviceStateError(
                "Only a device in ERROR state can be reset."
            )

        self.simulate_failure = False
        self.status = DeviceStatus.DISCONNECTED

    def read_measurement(self, session_id: str) -> MeasurementReading:
        if self.status != DeviceStatus.CONNECTED:
            raise DeviceStateError(
                "Device is not ready to measure."
            )

        if self.simulate_failure:
            self.status = DeviceStatus.ERROR
            raise DeviceMeasurementError(
                "Simulated device measurement failure."
            )

        self.status = DeviceStatus.MEASURING
        self.reading_counter += 1

        reading = MeasurementReading(
            reading_id=self.reading_counter,
            session_id=session_id,
            timestamp=datetime.now(),
            temperature=round(random.uniform(20.0, 30.0), 2),
            pressure=round(random.uniform(95.0, 105.0), 2),
            intensity=round(random.uniform(0.0, 100.0), 2),
        )

        self.status = DeviceStatus.CONNECTED
        return reading
