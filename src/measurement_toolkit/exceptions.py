class MeasurementToolkitError(RuntimeError):
    """Base exception for the measurement toolkit."""


class DeviceStateError(MeasurementToolkitError):
    """Raised when an operation is invalid for the current device state."""


class DeviceMeasurementError(MeasurementToolkitError):
    """Raised when the device fails to collect a measurement."""
