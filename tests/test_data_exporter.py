import pandas as pd
import pytest

from measurement_toolkit.controller import MeasurementController
from measurement_toolkit.data_exporter import DataExporter
from measurement_toolkit.device_simulator import SimulatedDevice


def test_export_csv(tmp_path):
    controller = MeasurementController(SimulatedDevice())
    controller.start_session()

    for _ in range(3):
        controller.take_reading()

    controller.stop_session()

    output_file = tmp_path / "measurements.csv"

    exporter = DataExporter()
    result = exporter.export_csv(
        controller.readings,
        str(output_file),
    )

    assert result.exists()

    dataframe = pd.read_csv(result)

    assert len(dataframe) == 3
    assert "reading_id" in dataframe.columns
    assert "session_id" in dataframe.columns
    assert "temperature" in dataframe.columns
    assert "pressure" in dataframe.columns
    assert "intensity" in dataframe.columns


def test_export_empty_readings():
    exporter = DataExporter()

    with pytest.raises(ValueError, match="Cannot export empty measurement data"):
        exporter.export_csv([], "data/empty.csv")
