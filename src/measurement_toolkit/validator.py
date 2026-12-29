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

            if reading.temperature < 20.0 or reading.temperature > 30.0:
                errors.append(
                    f"Temperature out of range: {reading.temperature}"
                )

            if reading.pressure < 95.0 or reading.pressure > 105.0:
                errors.append(
                    f"Pressure out of range: {reading.pressure}"
                )

            if reading.intensity < 0.0 or reading.intensity > 100.0:
                errors.append(
                    f"Intensity out of range: {reading.intensity}"
                )

            if reading.timestamp is None:
                errors.append(
                    f"Missing timestamp for reading: {reading.reading_id}"
                )

        return errors
