import pytest

from measurement_toolkit.device_simulator import SimulatedDevice
from measurement_toolkit.models import DeviceStatus
from measurement_toolkit.exceptions import (
    DeviceStateError,
    DeviceMeasurementError,
)


def test_connect_rejects_already_connected_device():
    device = SimulatedDevice()
    device.connect()

    with pytest.raises(DeviceStateError):
        device.connect()


def test_disconnect_rejects_measuring_device():
    device = SimulatedDevice()
    device.status = DeviceStatus.MEASURING

    with pytest.raises(DeviceStateError):
        device.disconnect()


def test_reading_rejects_disconnected_device():
    device = SimulatedDevice()

    with pytest.raises(DeviceStateError):
        device.read_measurement("test-session")


def test_simulated_failure_raises_specific_exception():
    device = SimulatedDevice()
    device.connect()
    device.simulate_failure = True

    with pytest.raises(DeviceMeasurementError):
        device.read_measurement("test-session")

    assert device.status == DeviceStatus.ERROR


def test_device_can_reset_after_error():
    device = SimulatedDevice()
    device.connect()
    device.simulate_failure = True

    with pytest.raises(DeviceMeasurementError):
        device.read_measurement("test-session")

    device.reset()

    assert device.status == DeviceStatus.DISCONNECTED
    assert device.simulate_failure is False


def test_device_cannot_disconnect_directly_after_error():
    device = SimulatedDevice()
    device.connect()
    device.simulate_failure = True

    with pytest.raises(DeviceMeasurementError):
        device.read_measurement("test-session")

    with pytest.raises(DeviceStateError):
        device.disconnect()

    assert device.status == DeviceStatus.ERROR


def test_reset_rejects_non_error_state():
    device = SimulatedDevice()
    device.connect()

    with pytest.raises(DeviceStateError):
        device.reset()

    assert device.status == DeviceStatus.CONNECTED
