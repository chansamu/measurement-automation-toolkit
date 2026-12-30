# System Architecture

## 1. Overview

Measurement Automation Toolkit is designed as a modular Python application that separates user interaction, measurement workflow orchestration, device operations, and data processing.

The current implementation uses a simulated measurement device. The architecture provides an interface abstraction that could support a future implementation connected to physical measurement hardware.

## 2. Architectural Design

The application follows a layered architecture.

```mermaid
flowchart TB
    A["Presentation Layer<br/>Streamlit Dashboard"]
    B["Application Layer<br/>Measurement Controller"]
    C["Core Layer<br/>Models · Device Interface · Validator"]
    D["Infrastructure Layer<br/>Device Simulator · Data Exporter · Logger"]
    E["Data Processing<br/>Data Processor"]

    A --> B
    B --> C
    B --> D
    B --> E
    A --> E
    A --> D
```

### Presentation Layer

**Dashboard (`dashboard/app.py`)**

Provides the user interface for:

- Connecting to and controlling the simulated device.
- Starting and stopping measurement sessions.
- Collecting individual measurements.
- Configuring automatic measurements.
- Monitoring measurement trends and history.
- Viewing statistics and validation results.
- Exporting measurement data.

The dashboard uses Streamlit and communicates with the measurement controller and data-processing components.

### Application Layer

**Measurement Controller (`controller.py`)**

Coordinates the measurement workflow and manages measurement sessions.

Its responsibilities include:

- Starting and stopping measurement sessions.
- Managing the collection of measurement readings.
- Coordinating manual and automatic measurements.
- Tracking automatic measurement progress.
- Handling device errors and recovery.
- Recording workflow events.

The controller depends on the device interface rather than a specific hardware implementation.

### Core Layer

**Data Models (`models.py`)**

Defines the main data structures:

- `DeviceStatus`: represents the device state.
- `MeasurementReading`: represents an individual measurement.
- `MeasurementSession`: represents a measurement session.

Each reading has its own `reading_id` and is associated with a `session_id`.

**Device Interface (`device_interface.py`)**

Defines the expected device operations using Python's `Protocol`.

The interface specifies operations such as:

- `connect()`
- `disconnect()`
- `reset()`
- `read_measurement()`

This abstraction separates measurement control logic from the implementation of a particular device.

**Data Validator (`validator.py`)**

Checks measurement data for:

- Duplicate reading IDs.
- Values outside configured measurement ranges.
- Missing timestamps.

### Infrastructure Layer

**Device Simulator (`device_simulator.py`)**

Implements the device interface and simulates measurement behavior.

It provides:

- Device connection and disconnection.
- Simulated measurement readings.
- Measurement failure simulation.
- Device reset and recovery.

**Data Exporter (`data_exporter.py`)**

Exports collected measurement readings to CSV files.

**Logger (`logger.py`)**

Configures application logging for measurement operations, errors, and device events.

### Data Processing

**Data Processor (`data_processor.py`)**

Uses Pandas to:

- Convert measurement readings into a DataFrame.
- Calculate summary statistics.
- Prepare measurement data for visualization and export.

## 3. Measurement Workflow

A typical measurement session follows this workflow:

```mermaid
flowchart TD
    A["Start"] --> B["Connect Device"]
    B --> C["Create Measurement Session"]
    C --> D["Collect Measurement"]
    D --> E["Validate and Process Data"]
    E --> F{"More Readings?"}
    F -->|Yes| D
    F -->|No| G["Display Results"]
    G --> H["Export CSV if Required"]
    H --> I["Stop Session"]
    I --> J["Disconnect Device"]
    J --> K["End"]
```

The dashboard supports both manual and automatic measurement collection.

Automatic measurements use configurable reading counts and intervals. The dashboard periodically executes individual measurement steps, allowing the user interface to remain responsive while measurements are being collected.

## 4. Device State Management

The simulated device uses four states:

| State | Description |
|---|---|
| `DISCONNECTED` | Device is not connected. |
| `CONNECTED` | Device is connected and ready for measurements. |
| `MEASURING` | Device is performing a measurement. |
| `ERROR` | A device operation has failed. |

The main state transitions are:

```mermaid
stateDiagram-v2
    [*] --> DISCONNECTED
    DISCONNECTED --> CONNECTED: connect()
    CONNECTED --> MEASURING: read_measurement()
    MEASURING --> CONNECTED: measurement completed
    CONNECTED --> DISCONNECTED: disconnect()
    CONNECTED --> ERROR: measurement failure
    MEASURING --> ERROR: measurement failure
    ERROR --> DISCONNECTED: reset()
```

In the current synchronous simulator, `MEASURING` is a transient state. A successful measurement returns the device to `CONNECTED` within the same operation.

## 5. Error Handling and Recovery

The application defines custom exceptions:

- `MeasurementToolkitError`: base exception for toolkit errors.
- `DeviceStateError`: raised when an operation is invalid for the current device state.
- `DeviceMeasurementError`: raised when a measurement operation fails.

When a simulated measurement failure occurs:

1. The device enters the `ERROR` state.
2. The measurement operation raises an exception.
3. The controller records the error and stops automatic measurement if it is active.
4. When the session is stopped, the controller resets the device.
5. The device returns to `DISCONNECTED` and can start a new session.

This approach makes device failures explicit and provides a defined recovery path.

## 6. Design Decisions

### Separation of Concerns

Each module has a focused responsibility. This makes the code easier to maintain, test, and extend.

### Device Abstraction

The `MeasurementDevice` Protocol defines the operations expected from a measurement device. A future hardware implementation could provide the same operations without requiring the controller to depend directly on the simulator.

### Session and Reading Identification

A measurement session has a unique `session_id`, while each individual reading has a `reading_id`. This allows readings to be associated with their corresponding session.

### Testability

The application separates device behavior and measurement orchestration, making it possible to test normal workflows, invalid states, and error recovery independently.

## 7. Current Scope and Future Extensions

The current implementation is a software-only prototype. It does not communicate with physical measurement hardware or industrial communication protocols.

Potential future extensions include:

- Implementing a hardware-specific device adapter.
- Supporting additional measurement device implementations.
- Adding integration tests with physical or simulated hardware interfaces.
- Extending measurement configuration and monitoring capabilities.
