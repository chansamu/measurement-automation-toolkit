import time
from datetime import datetime

import streamlit as st

st.set_page_config(
    page_title="Measurement Automation Toolkit",
    page_icon="📊",
    layout="wide",
)

from measurement_toolkit.controller import MeasurementController
from measurement_toolkit.data_exporter import DataExporter
from measurement_toolkit.data_processor import DataProcessor
from measurement_toolkit.device_simulator import SimulatedDevice
from measurement_toolkit.validator import DataValidator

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
        st.session_state.measurement_success = None
        st.session_state.automatic_success = None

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
        st.session_state.automatic_success = None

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
        st.session_state.simulate_failure_checkbox = False
        controller.device.simulate_failure = False


def start_automatic_measurement():
    controller = st.session_state.controller

    try:
        controller.start_automatic_measurement(
            reading_count=st.session_state.reading_count_input,
            interval_seconds=st.session_state.interval_input,
        )

        st.session_state.next_automatic_reading_at = time.monotonic()
        st.session_state.measurement_error = None
        st.session_state.measurement_success = None
        st.session_state.automatic_success = None

    except (RuntimeError, ValueError) as error:
        st.session_state.measurement_error = str(error)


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

if "automatic_success" not in st.session_state:
    st.session_state.automatic_success = None

if "simulate_failure_checkbox" not in st.session_state:
    st.session_state.simulate_failure_checkbox = False

if "reading_count_input" not in st.session_state:
    st.session_state.reading_count_input = 10

if "interval_input" not in st.session_state:
    st.session_state.interval_input = 1.0

if "next_automatic_reading_at" not in st.session_state:
    st.session_state.next_automatic_reading_at = 0.0


controller = st.session_state.controller


# Page title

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


# Manual Measurement

st.divider()
st.header("Manual Measurement")

st.button(
    "Take Measurement",
    disabled=(
        not st.session_state.measurement_active
        or controller.automatic_measurement_active
    ),
    use_container_width=True,
    on_click=take_measurement,
)

if st.session_state.measurement_success:
    st.success(st.session_state.measurement_success)


# Automatic Measurement

st.divider()
st.header("Automatic Measurement")

col1, col2 = st.columns(2)

with col1:
    st.number_input(
        "Number of readings",
        min_value=1,
        max_value=1000,
        step=1,
        key="reading_count_input",
        disabled=(
            not st.session_state.measurement_active
            or controller.automatic_measurement_active
        ),
    )

with col2:
    st.number_input(
        "Interval between readings (seconds)",
        min_value=0.0,
        max_value=3600.0,
        step=0.5,
        key="interval_input",
        disabled=(
            not st.session_state.measurement_active
            or controller.automatic_measurement_active
        ),
    )

st.button(
    "Run Automatic Measurement",
    disabled=(
        not st.session_state.measurement_active
        or controller.automatic_measurement_active
    ),
    use_container_width=True,
    on_click=start_automatic_measurement,
)


@st.fragment(run_every=0.2)
def automatic_measurement_panel():

    controller = st.session_state.controller

    if controller.automatic_measurement_active:

        current_time = time.monotonic()

        if current_time >= st.session_state.next_automatic_reading_at:

            try:
                controller.take_automatic_measurement_step()

                st.session_state.next_automatic_reading_at = (
                    time.monotonic()
                    + controller.automatic_measurement_interval
                )

            except RuntimeError as error:
                st.session_state.measurement_error = str(error)
                st.session_state.automatic_success = None
                st.session_state.measurement_success = None

                controller.device.simulate_failure = False

                st.rerun()

        completed = controller.automatic_measurement_completed
        target = controller.automatic_measurement_target

        progress = completed / target if target > 0 else 0.0

        st.progress(
            progress,
            text=f"Measurement progress: {completed} / {target}",
        )

        if controller.automatic_measurement_active:

            st.info("Automatic measurement is running.")

            if st.button(
                "Stop Automatic Measurement",
                use_container_width=True,
                key="stop_automatic_measurement",
            ):
                controller.stop_automatic_measurement()

                st.session_state.automatic_success = (
                    f"Measurement stopped. "
                    f"{controller.automatic_measurement_completed} "
                    f"readings collected."
                )

                st.rerun(scope="fragment")

        else:
            if st.session_state.measurement_error:
                st.error(st.session_state.measurement_error)

            else:
                st.session_state.automatic_success = (
                    f"Automatic measurement completed! "
                    f"{completed} readings collected."
                )

                st.success(st.session_state.automatic_success)
                st.rerun()

    elif st.session_state.automatic_success:
        st.success(st.session_state.automatic_success)


automatic_measurement_panel()


# Real-time Measurement Visualization

st.divider()
st.header("Real-time Measurement Trends")


@st.fragment(run_every=0.5)
def measurement_charts():

    controller = st.session_state.controller

    if not controller.readings:
        st.info("Charts will appear when measurements are collected.")
        return

    dataframe = st.session_state.data_processor.to_dataframe(
        controller.readings
    )

    chart_data = dataframe.set_index("reading_id")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.caption("Temperature (°C)")
        st.line_chart(
            chart_data[["temperature"]],
            height=250,
        )

    with col2:
        st.caption("Pressure")
        st.line_chart(
            chart_data[["pressure"]],
            height=250,
        )

    with col3:
        st.caption("Intensity")
        st.line_chart(
            chart_data[["intensity"]],
            height=250,
        )


measurement_charts()


# Latest Reading

st.divider()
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

    dataframe = st.session_state.data_processor.to_dataframe(
        controller.readings
    )

    csv_data = dataframe.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download CSV",
        data=csv_data,
        file_name="measurement_results.csv",
        mime="text/csv",
        use_container_width=True,
    )

    if st.button(
        "Save CSV to Project",
        use_container_width=True,
    ):
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

            output_path = (
                f"data/measurement_results_{timestamp}.csv"
            )

            saved_file = st.session_state.exporter.export_csv(
                controller.readings,
                output_path,
            )

            st.success(f"Measurement data saved to: {saved_file}")

        except (OSError, ValueError) as error:
            st.error(f"Could not save measurement data: {error}")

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
