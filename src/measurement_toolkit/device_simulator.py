import random
from datetime import datetime

from measurement_toolkit.device_interface import MeasurementDevice
from measurement_toolkit.models import (
    DeviceStatus,
    MeasurementReading,
)


class SimulatedDevice:

    def __init__(self):
        self.status = DeviceStatus.DISCONNECTED
        self.reading_counter = 0
        self.simulate_failure = False

    def connect(self) -> None:
        if self.status != DeviceStatus.DISCONNECTED:
            raise RuntimeError("Device is not disconnected.")

        self.status = DeviceStatus.CONNECTED

    def disconnect(self) -> None:
        if self.status == DeviceStatus.MEASURING:
            raise RuntimeError("Cannot disconnect while measuring.")

        self.status = DeviceStatus.DISCONNECTED

    def read_measurement(self, session_id: str) -> MeasurementReading:
        if self.status != DeviceStatus.CONNECTED:
            raise RuntimeError("Device is not ready to measure.")
        if self.simulate_failure:
            self.status = DeviceStatus.ERROR
            raise RuntimeError("Simulated device measurement failure.")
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

