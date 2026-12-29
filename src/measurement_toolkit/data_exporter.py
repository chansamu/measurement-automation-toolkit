from pathlib import Path

from measurement_toolkit.data_processor import DataProcessor
from measurement_toolkit.models import MeasurementReading


class DataExporter:

    def __init__(self):
        self.processor = DataProcessor()

    def export_csv(
        self,
        readings: list[MeasurementReading],
        output_path: str,
    ) -> Path:

        if not readings:
            raise ValueError("Cannot export empty measurement data.")

        dataframe = self.processor.to_dataframe(readings)

        file_path = Path(output_path)
        file_path.parent.mkdir(parents=True, exist_ok=True)

        dataframe.to_csv(file_path, index=False)

        return file_path
