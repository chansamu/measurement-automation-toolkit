import pytest

from measurement_toolkit.controller import MeasurementController
from measurement_toolkit.device_simulator import SimulatedDevice


def create_controller():
    return MeasurementController(SimulatedDevice())


def test_automatic_measurement_collects_requested_number_of_readings():
    controller = create_controller()
    controller.start_session()

    readings = controller.run_automatic_measurement(
        reading_count=5,
        interval_seconds=0,
    )

    assert len(readings) == 5
    assert len(controller.readings) == 5

    assert all(
        reading.session_id == controller.current_session.session_id
        for reading in readings
    )

    controller.stop_session()


def test_automatic_measurement_waits_between_readings(monkeypatch):
    controller = create_controller()
    controller.start_session()

    sleep_calls = []

    monkeypatch.setattr(
        "measurement_toolkit.controller.time.sleep",
        lambda seconds: sleep_calls.append(seconds),
    )

    controller.run_automatic_measurement(
        reading_count=3,
        interval_seconds=0.5,
    )

    # Three readings require only two waiting periods.
    assert sleep_calls == [0.5, 0.5]

    controller.stop_session()


@pytest.mark.parametrize(
    "reading_count, interval_seconds",
    [
        (0, 1.0),
        (-1, 1.0),
        (3, -0.5),
    ],
)
def test_automatic_measurement_rejects_invalid_parameters(
    reading_count,
    interval_seconds,
):
    controller = create_controller()
    controller.start_session()

    with pytest.raises(ValueError):
        controller.run_automatic_measurement(
            reading_count=reading_count,
            interval_seconds=interval_seconds,
        )

    assert len(controller.readings) == 0

    controller.stop_session()
