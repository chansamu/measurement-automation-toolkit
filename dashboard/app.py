
import streamlit as st

from measurement_toolkit.device_simulator import SimulatedDevice
from measurement_toolkit.controller import MeasurementController
from measurement_toolkit.data_processor import DataProcessor
from measurement_toolkit.validator import DataValidator
from measurement_toolkit.data_exporter import DataExporter


# Callback functions

def update_failure_setting():
    controller = st.session_state.controller
    controller.device.simulate_failure = (
        st.session_state.simulate_failure_checkbox
    )


def start_measurement():
    controller = st.session_state.controller

    try:
        controller.start_session()
        st.session_state.measurement_active = True
        st.session_state.measurement_error = None

        st.session_state.simulate_failure_checkbox = False
        controller.device.simulate_failure = False

    except RuntimeError as error:
        st.session_state.measurement_error = str(error)


def stop_measurement():
    controller = st.session_state.controller

    try:
        controller.stop_session()
        st.session_state.measurement_active = False
        st.session_state.measurement_error = None

        st.session_state.simulate_failure_checkbox = False
        controller.device.simulate_failure = False

    except RuntimeError as error:
        st.session_state.measurement_error = str(error)


def take_measurement():
    controller = st.session_state.controller

    try:
        reading = controller.take_reading()

        st.session_state.measurement_error = None
        st.session_state.measurement_success = (
            f"Reading #{reading.reading_id} collected successfully!"
        )

    except RuntimeError as error:
        st.session_state.measurement_error = str(error)

        # Reset the one-shot failure setting
        st.session_state.simulate_failure_checkbox = False
        controller.device.simulate_failure = False


# Initialize application components

if "controller" not in st.session_state:
    st.session_state.controller = MeasurementController(
        SimulatedDevice()
    )

if "data_processor" not in st.session_state:
    st.session_state.data_processor = DataProcessor()

if "validator" not in st.session_state:
    st.session_state.validator = DataValidator()

if "exporter" not in st.session_state:
    st.session_state.exporter = DataExporter()

if "measurement_active" not in st.session_state:
    st.session_state.measurement_active = False

if "measurement_error" not in st.session_state:
    st.session_state.measurement_error = None

if "measurement_success" not in st.session_state:
    st.session_state.measurement_success = None

if "simulate_failure_checkbox" not in st.session_state:
    st.session_state.simulate_failure_checkbox = False


controller = st.session_state.controller


# Page title

st.set_page_config(
    page_title="Measurement Automation Toolkit",
    page_icon="📊",
    layout="wide",
)

st.title("Measurement Automation Toolkit")

st.write(
    "A Python-based prototype for automated measurement, "
    "data processing, validation and export."
)


# Device Control

st.divider()
st.header("Device Control")

device_status = controller.device.status.value

st.write(f"Device status: **{device_status.upper()}**")

if device_status == "error":
    st.error("Device status: ERROR")

if st.session_state.measurement_error:
    st.error(st.session_state.measurement_error)


st.checkbox(
    "Simulate device failure on next reading",
    key="simulate_failure_checkbox",
    disabled=not st.session_state.measurement_active,
    on_change=update_failure_setting,
)


col1, col2 = st.columns(2)

with col1:
    st.button(
        "Start Measurement",
        disabled=st.session_state.measurement_active,
        use_container_width=True,
        on_click=start_measurement,
    )

with col2:
    st.button(
        "Stop Measurement",
        disabled=not st.session_state.measurement_active,
        use_container_width=True,
        on_click=stop_measurement,
    )


# Measurement

st.divider()
st.header("Measurement")

st.button(
    "Take Measurement",
    disabled=not st.session_state.measurement_active,
    use_container_width=True,
    on_click=take_measurement,
)

if st.session_state.measurement_success:
    st.success(st.session_state.measurement_success)

if st.session_state.measurement_error:
    st.error(st.session_state.measurement_error)


# Latest Reading

st.subheader("Latest Reading")

if controller.readings:

    latest_reading = controller.readings[-1]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Temperature",
        f"{latest_reading.temperature:.2f} °C",
    )

    col2.metric(
        "Pressure",
        f"{latest_reading.pressure:.2f}",
    )

    col3.metric(
        "Intensity",
        f"{latest_reading.intensity:.2f}",
    )

else:
    st.info("No measurements collected yet.")


# Measurement History

st.divider()
st.header("Measurement History")

if controller.readings:

    dataframe = st.session_state.data_processor.to_dataframe(
        controller.readings
    )

    st.dataframe(
        dataframe,
        use_container_width=True,
        hide_index=True,
    )

    st.subheader("Measurement Statistics")

    statistics = st.session_state.data_processor.calculate_statistics(
        controller.readings
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Readings",
        statistics["total_readings"],
    )

    col2.metric(
        "Average Temperature",
        f'{statistics["average_temperature"]:.2f} °C',
    )

    col3.metric(
        "Maximum Pressure",
        f'{statistics["max_pressure"]:.2f}',
    )

    col4.metric(
        "Average Intensity",
        f'{statistics["average_intensity"]:.2f}',
    )

else:
    st.info("No measurement history available.")


# Export Measurement Data

st.divider()
st.header("Export Measurement Data")

if controller.readings:

    csv_data = st.session_state.data_processor.to_dataframe(
        controller.readings
    ).to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download CSV",
        data=csv_data,
        file_name="measurement_results.csv",
        mime="text/csv",
        use_container_width=True,
    )

else:
    st.info("Collect measurements before exporting data.")


# Data Quality Validation

st.divider()
st.header("Data Quality Validation")

if controller.readings:

    validation_errors = st.session_state.validator.validate(
        controller.readings
    )

    if validation_errors:
        st.error(
            f"Found {len(validation_errors)} data quality issue(s)."
        )

        for error in validation_errors:
            st.warning(error)

    else:
        st.success("All measurement readings passed validation.")

else:
    st.info("No data available for validation.")

