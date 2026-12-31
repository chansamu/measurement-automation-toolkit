import time
from datetime import datetime
from uuid import uuid4

from measurement_toolkit.device_interface import MeasurementDevice
from measurement_toolkit.logger import setup_logger
from measurement_toolkit.models import (
    DeviceStatus,
    MeasurementReading,
    MeasurementSession,
)


class MeasurementController:

    def __init__(self, device: MeasurementDevice):
        self.logger = setup_logger()
        self.device = device
        self.current_session = None
        self.readings = []

        # Automatic measurement state
        self.automatic_measurement_active = False
        self.automatic_measurement_target = 0
        self.automatic_measurement_completed = 0
        self.automatic_measurement_interval = 0.0

    def start_session(self) -> MeasurementSession:
        if self.current_session is not None:
            raise RuntimeError("A measurement session is already active.")

        self.device.connect()

        session = MeasurementSession(
            session_id=str(uuid4()),
            started_at=datetime.now(),
        )

        self.current_session = session
        self.readings = []

        self.logger.info(
            f"Measurement session started: {session.session_id}"
        )

        return session

    def take_reading(self) -> MeasurementReading:
        if self.current_session is None:
            raise RuntimeError("No active measurement session.")

        try:
            reading = self.device.read_measurement(
                self.current_session.session_id
            )

            self.readings.append(reading)

            self.logger.info(
                f"Reading collected: ID={reading.reading_id}"
            )

            return reading

        except RuntimeError as error:
            self.logger.error(f"Measurement failed: {error}")
            raise

    def start_automatic_measurement(
        self,
        reading_count: int,
        interval_seconds: float,
    ) -> None:

        if self.current_session is None:
            raise RuntimeError("No active measurement session.")

        if self.automatic_measurement_active:
            raise RuntimeError("Automatic measurement is already running.")

        if reading_count <= 0:
            raise ValueError("Reading count must be greater than zero.")

        if interval_seconds < 0:
            raise ValueError("Measurement interval cannot be negative.")

        self.automatic_measurement_target = reading_count
        self.automatic_measurement_completed = 0
        self.automatic_measurement_interval = interval_seconds
        self.automatic_measurement_active = True

        self.logger.info(
            f"Automatic measurement started: "
            f"{reading_count} readings, "
            f"{interval_seconds} second interval"
        )

    def take_automatic_measurement_step(
        self,
    ) -> MeasurementReading | None:

        if not self.automatic_measurement_active:
            return None

        try:
            reading = self.take_reading()
            self.automatic_measurement_completed += 1

            if (
                self.automatic_measurement_completed
                >= self.automatic_measurement_target
            ):
                self.automatic_measurement_active = False

                self.logger.info(
                    "Automatic measurement completed: "
                    f"{self.automatic_measurement_completed} readings"
                )

            return reading

        except RuntimeError:
            self.automatic_measurement_active = False
            raise

    def stop_automatic_measurement(self) -> None:
        if self.automatic_measurement_active:
            self.automatic_measurement_active = False

            self.logger.info(
                "Automatic measurement stopped by user: "
                f"{self.automatic_measurement_completed} readings completed"
            )

    def run_automatic_measurement(
        self,
        reading_count: int,
        interval_seconds: float,
    ) -> list[MeasurementReading]:

        if self.current_session is None:
            raise RuntimeError("No active measurement session.")

        if self.automatic_measurement_active:
            raise RuntimeError(
                "Another automatic measurement is already running."
            )

        if reading_count <= 0:
            raise ValueError("Reading count must be greater than zero.")

        if interval_seconds < 0:
            raise ValueError("Measurement interval cannot be negative.")

        collected_readings = []

        self.logger.info(
            f"Automatic measurement started: "
            f"{reading_count} readings, "
            f"{interval_seconds} second interval"
        )

        try:
            for index in range(reading_count):

                reading = self.take_reading()
                collected_readings.append(reading)

                if index < reading_count - 1:
                    time.sleep(interval_seconds)

        except RuntimeError:
            self.automatic_measurement_active = False
            self.logger.warning(
                "Automatic measurement stopped due to an error."
            )
            raise

        self.logger.info(
            f"Automatic measurement completed: "
            f"{len(collected_readings)} readings"
        )

        return collected_readings

    def stop_session(self) -> MeasurementSession:
        if self.current_session is None:
            raise RuntimeError("No active measurement session.")

        self.stop_automatic_measurement()

        if self.device.status == DeviceStatus.ERROR:
            self.device.reset()

            self.logger.warning(
                "Device reset after measurement failure."
            )

        elif self.device.status == DeviceStatus.CONNECTED:
            self.device.disconnect()

        else:
            raise RuntimeError(
                "Cannot stop session while device is in "
                f"{self.device.status.value} state."
            )

        self.current_session.ended_at = datetime.now()
        completed_session = self.current_session
        self.current_session = None

        self.logger.info(
            f"Measurement session stopped: "
            f"{completed_session.session_id}"
        )

        return completed_session
