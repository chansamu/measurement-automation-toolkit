
from datetime import datetime
from uuid import uuid4

from measurement_toolkit.device_interface import MeasurementDevice
from measurement_toolkit.models import (
    MeasurementSession,
    MeasurementReading,
)
from measurement_toolkit.logger import setup_logger


class MeasurementController:

    def __init__(self, device: MeasurementDevice):
        self.logger = setup_logger()
        self.device = device
        self.current_session = None
        self.readings = []

    def start_session(self) -> MeasurementSession:
        if self.current_session is not None:
            raise RuntimeError("A measurement session is already active.")

        self.device.connect()

        session = MeasurementSession(
            session_id=str(uuid4()),
            started_at=datetime.now(),
        )

        self.current_session = session
        self.logger.info(
            f"Measurement session started: {session.session_id}"
        )
        self.readings = []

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
            self.logger.error(
                f"Measurement failed: {error}"
            )
            raise

    def stop_session(self) -> MeasurementSession:
        if self.current_session is None:
            raise RuntimeError("No active measurement session.")

        self.device.disconnect()

        self.current_session.ended_at = datetime.now()
        completed_session = self.current_session
        self.current_session = None

        self.logger.info(
            f"Measurement session stopped: {completed_session.session_id}"
        )

        return completed_session

