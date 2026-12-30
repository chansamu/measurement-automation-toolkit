import pytest

from measurement_toolkit.controller import MeasurementController
from measurement_toolkit.device_simulator import SimulatedDevice
from measurement_toolkit.models import DeviceStatus


def create_controller():
    device = SimulatedDevice()
    return MeasurementController(device)


def test_start_session():
    controller = create_controller()

    session = controller.start_session()

    assert session.session_id is not None
    assert session.started_at is not None
    assert controller.device.status == DeviceStatus.CONNECTED


def test_take_multiple_readings():
    controller = create_controller()
    controller.start_session()

    first = controller.take_reading()
    second = controller.take_reading()
    third = controller.take_reading()

    assert len(controller.readings) == 3
    assert first.reading_id == 1
    assert second.reading_id == 2
    assert third.reading_id == 3

    assert first.session_id == second.session_id == third.session_id


def test_stop_session():
    controller = create_controller()
    controller.start_session()

    session = controller.stop_session()

    assert session.ended_at is not None
    assert controller.current_session is None
    assert controller.device.status == DeviceStatus.DISCONNECTED


def test_cannot_take_reading_without_session():
    controller = create_controller()

    with pytest.raises(RuntimeError, match="No active measurement session"):
        controller.take_reading()


def test_cannot_stop_without_session():
    controller = create_controller()

    with pytest.raises(RuntimeError, match="No active measurement session"):
        controller.stop_session()


def test_controller_handles_device_failure():
    controller = create_controller()
    controller.start_session()

    controller.device.simulate_failure = True

    with pytest.raises(
        RuntimeError,
        match="Simulated device measurement failure",
    ):
        controller.take_reading()

    assert controller.device.status == DeviceStatus.ERROR
    assert len(controller.readings) == 0

    controller.stop_session()

    assert controller.device.status == DeviceStatus.DISCONNECTED
    assert controller.current_session is None


def test_controller_can_start_new_session_after_device_failure():
    controller = create_controller()
    controller.start_session()

    controller.device.simulate_failure = True

    with pytest.raises(RuntimeError):
        controller.take_reading()

    controller.stop_session()

    assert controller.device.status == DeviceStatus.DISCONNECTED
    assert controller.device.simulate_failure is False

    new_session = controller.start_session()
    reading = controller.take_reading()

    assert reading.session_id == new_session.session_id
    assert len(controller.readings) == 1
    assert controller.device.status == DeviceStatus.CONNECTED

    controller.stop_session()
