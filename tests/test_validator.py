from datetime import datetime

from measurement_toolkit.models import MeasurementReading
from measurement_toolkit.validator import DataValidator


def test_valid_reading():
    reading = MeasurementReading(
        reading_id=1,
        session_id="test-session",
        timestamp=datetime.now(),
        temperature=25.0,
        pressure=100.0,
        intensity=50.0,
    )

    errors = DataValidator().validate([reading])

    assert errors == []


def test_temperature_out_of_range():
    reading = MeasurementReading(
        reading_id=1,
        session_id="test-session",
        timestamp=datetime.now(),
        temperature=45.0,
        pressure=100.0,
        intensity=50.0,
    )

    errors = DataValidator().validate([reading])

    assert any("Temperature out of range" in error for error in errors)


def test_duplicate_reading_id():
    reading1 = MeasurementReading(
        1, "test-session", datetime.now(), 25.0, 100.0, 50.0
    )

    reading2 = MeasurementReading(
        1, "test-session", datetime.now(), 26.0, 101.0, 60.0
    )

    errors = DataValidator().validate([reading1, reading2])

    assert any("Duplicate reading ID" in error for error in errors)


def test_missing_timestamp():
    reading = MeasurementReading(
        1, "test-session", None, 25.0, 100.0, 50.0
    )

    errors = DataValidator().validate([reading])

    assert any("Missing timestamp" in error for error in errors)
