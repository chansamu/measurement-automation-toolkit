import pytest

from measurement_toolkit.controller import MeasurementController
from measurement_toolkit.device_simulator import SimulatedDevice


def create_controller():
    return MeasurementController(SimulatedDevice())


def test_start_automatic_measurement():
    controller = create_controller()
    controller.start_session()

    controller.start_automatic_measurement(
        reading_count=5,
        interval_seconds=1.0,
    )

    assert controller.automatic_measurement_active is True
    assert controller.automatic_measurement_target == 5
    assert controller.automatic_measurement_completed == 0
    assert controller.automatic_measurement_interval == 1.0

    controller.stop_session()


def test_automatic_measurement_step_collects_one_reading():
    controller = create_controller()
    controller.start_session()

    controller.start_automatic_measurement(
        reading_count=3,
        interval_seconds=0,
    )

    reading = controller.take_automatic_measurement_step()

    assert reading is not None
    assert reading.reading_id == 1
    assert len(controller.readings) == 1
    assert controller.automatic_measurement_completed == 1
    assert controller.automatic_measurement_active is True

    controller.stop_session()


def test_automatic_measurement_stops_after_target_is_reached():
    controller = create_controller()
    controller.start_session()

    controller.start_automatic_measurement(
        reading_count=2,
        interval_seconds=0,
    )

    controller.take_automatic_measurement_step()
    controller.take_automatic_measurement_step()

    assert len(controller.readings) == 2
    assert controller.automatic_measurement_completed == 2
    assert controller.automatic_measurement_active is False

    controller.stop_session()


def test_stop_automatic_measurement():
    controller = create_controller()
    controller.start_session()

    controller.start_automatic_measurement(
        reading_count=5,
        interval_seconds=0,
    )

    controller.take_automatic_measurement_step()
    controller.stop_automatic_measurement()

    assert controller.automatic_measurement_active is False
    assert controller.automatic_measurement_completed == 1
    assert len(controller.readings) == 1

    # Stopping automatic measurement should not stop the session.
    assert controller.current_session is not None

    controller.stop_session()


def test_automatic_measurement_stops_after_device_failure():
    controller = create_controller()
    controller.start_session()

    controller.start_automatic_measurement(
        reading_count=5,
        interval_seconds=0,
    )

    controller.device.simulate_failure = True

    with pytest.raises(
        RuntimeError,
        match="Simulated device measurement failure",
    ):
        controller.take_automatic_measurement_step()

    assert controller.automatic_measurement_active is False
    assert controller.automatic_measurement_completed == 0
    assert len(controller.readings) == 0

    controller.stop_session()


def test_automatic_measurement_step_does_nothing_when_inactive():
    controller = create_controller()
    controller.start_session()

    result = controller.take_automatic_measurement_step()

    assert result is None
    assert len(controller.readings) == 0

    controller.stop_session()


@pytest.mark.parametrize(
    "reading_count, interval_seconds",
    [
        (0, 1.0),
        (-1, 1.0),
        (3, -0.5),
    ],
)
def test_start_automatic_measurement_rejects_invalid_parameters(
    reading_count,
    interval_seconds,
):
    controller = create_controller()
    controller.start_session()

    with pytest.raises(ValueError):
        controller.start_automatic_measurement(
            reading_count=reading_count,
            interval_seconds=interval_seconds,
        )

    assert controller.automatic_measurement_active is False

    controller.stop_session()
