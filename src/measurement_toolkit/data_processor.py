import pandas as pd

from measurement_toolkit.models import MeasurementReading


class DataProcessor:

    def to_dataframe(self, readings: list[MeasurementReading]) -> pd.DataFrame:
        records = [
            {
                "reading_id": reading.reading_id,
                "session_id": reading.session_id,
                "timestamp": reading.timestamp,
                "temperature": reading.temperature,
                "pressure": reading.pressure,
                "intensity": reading.intensity,
            }
            for reading in readings
        ]

        return pd.DataFrame(records)

    def calculate_statistics(self, readings: list[MeasurementReading]) -> dict:
        if not readings:
            return {}

        dataframe = self.to_dataframe(readings)

        return {
            "average_temperature": dataframe["temperature"].mean(),
            "max_pressure": dataframe["pressure"].max(),
            "average_intensity": dataframe["intensity"].mean(),
            "total_readings": len(dataframe),
        }
