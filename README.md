[🚀 Live Demo](https://measurement-automation-toolkit-dxcuhpk68yfyp6gqsucnc9.streamlit.app/)

Try the interactive dashboard directly in your browser. No installation required.

# Measurement Automation Toolkit

A Python-based software prototype for automated measurement control, data collection, validation, visualization, and export.

This project simulates a measurement device and demonstrates how a modular measurement automation system can be designed, tested, and operated without requiring physical hardware.

## Features

### Device Simulation
- Simulated measurement device with explicit device states.
- Device connection and disconnection management.
- Measurement failure simulation.
- Device reset and recovery after errors.

### Measurement Control
- Manual measurement collection.
- Automatic measurement with configurable reading count and interval.
- Measurement session management.
- Reading and session identification.

### Data Processing and Validation
- Structured measurement data using Python dataclasses.
- Data processing with Pandas.
- Statistical summaries.
- Validation of measurement ranges, timestamps, and duplicate reading IDs.

### Visualization and Export
- Interactive Streamlit dashboard.
- Real-time measurement trend charts.
- Measurement history and summary statistics.
- CSV data export.

### Reliability and Testing
- Custom exception classes for device errors.
- Logging of measurement operations and failures.
- Automated tests with Pytest.
- Tests covering normal operation, invalid states, failure handling, and recovery.

## Architecture

The project follows a modular, layered design:

| Component | Responsibility |
|---|---|
| Dashboard | User interaction and data visualization |
| Measurement Controller | Measurement sessions and workflow orchestration |
| Device Interface | Defines the expected device operations |
| Device Simulator | Simulates device behavior and measurement readings |
| Data Processor | Converts readings and calculates statistics |
| Data Validator | Checks measurement data quality |
| Data Exporter | Exports measurement results to CSV |
| Logger | Records system events and errors |

## Technology Stack

- Python
- Streamlit
- Pandas
- NumPy
- Pytest
- Git

## Project Structure

```text
measurement-automation-toolkit/
├── src/
│   └── measurement_toolkit/
│       ├── models.py
│       ├── device_interface.py
│       ├── device_simulator.py
│       ├── controller.py
│       ├── data_processor.py
│       ├── validator.py
│       ├── data_exporter.py
│       ├── exceptions.py
│       └── logger.py
├── dashboard/
│   └── app.py
├── tests/
├── config/
├── data/
├── docs/
├── logs/
├── requirements.txt
├── pyproject.toml
└── README.md
```

## Getting Started

### Requirements

- Python 3.11 or later
- pip

### Installation

Clone the repository:

```bash
git clone https://github.com/chansamu/measurement-automation-toolkit.git
cd measurement-automation-toolkit
```

Create and activate a virtual environment.

On macOS and Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the project and development dependencies:

```bash
python -m pip install -e ".[dev]"
```

### Run the Dashboard

```bash
streamlit run dashboard/app.py
```

Open the local URL displayed in the terminal, usually:

```text
http://localhost:8501
```

### Running Tests

Run the complete test suite:

```bash
python -m pytest -v
```

The test suite covers:

- Device connection and state management.
- Manual and automatic measurement workflows.
- Invalid measurement parameters.
- Device failures and recovery.
- Data validation.
- CSV export.

## Scope and Limitations

This is a software-only prototype using a simulated measurement device.

It does not currently include:

- Physical measurement hardware.
- Industrial communication protocols.
- Hardware-specific drivers.
- Production-level safety certification.
- Advanced signal processing.

The device interface is designed to provide an abstraction that could be implemented by a future physical device integration.

## Future Improvements

Potential extensions include:

- Integration with a physical measurement device.
- Additional measurement protocols and device implementations.
- Configurable measurement limits.
- More comprehensive system and integration tests.
- Improved dashboard configuration and monitoring.

## Author

Developed as an independent software engineering project to explore modular Python development, measurement automation, data quality, and reliable device control.
