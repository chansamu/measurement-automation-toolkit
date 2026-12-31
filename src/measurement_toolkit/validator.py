import math

from measurement_toolkit.models import MeasurementReading


class DataValidator:

    def validate(self, readings: list[MeasurementReading]) -> list[str]:
        errors = []
        seen_ids = set()

        for reading in readings:

            if reading.reading_id in seen_ids:
                errors.append(
                    f"Duplicate reading ID: {reading.reading_id}"
                )

            seen_ids.add(reading.reading_id)

            if (
                not isinstance(reading.session_id, str)
                or not reading.session_id.strip()
            ):
                errors.append(
                    f"Missing or invalid session ID for reading: "
                    f"{reading.reading_id}"
                )

            measurements = {
                "Temperature": (reading.temperature, 20.0, 30.0),
                "Pressure": (reading.pressure, 95.0, 105.0),
                "Intensity": (reading.intensity, 0.0, 100.0),
            }

            for name, (value, minimum, maximum) in measurements.items():

                if not math.isfinite(value):
                    errors.append(
                        f"{name} is not finite: {value}"
                    )

                elif value < minimum or value > maximum:
                    errors.append(
                        f"{name} out of range: {value}"
                    )

            if reading.timestamp is None:
                errors.append(
                    f"Missing timestamp for reading: {reading.reading_id}"
                )

        return errors
