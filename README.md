# ECU Validation Framework with CANoe & CAPL

## Overview
This repository contains a self-contained example of an automotive ECU validation
framework that leverages Vector CANoe and CAPL to simulate a diagnostics-focused
CAN network. The project models a typical ASPICE-compliant workflow in which test
cases are defined separately from execution logic, results are recorded with full
traceability, and artifacts are stored in a structured repository for reuse.

The framework simulates two virtual ECUs:
- **Tester ECU** (`TesterNode.can`) that issues UDS requests for multiple services
- **Responder ECU** (`ResponderNode.can`) that provides positive and negative UDS responses

A dedicated test management module orchestrates execution, validates responses,
and logs results in formats consumable by downstream tooling (CSV, JSON, plots).

## Repository Layout

```
.
├── canoe/                  # CANoe configuration and CAN database
│   ├── CAN_Network.dbc     # Sample CAN database used by the simulation
│   └── ValidationScenario.cfg  # Textual CANoe configuration referencing CAPL nodes
├── capl/                   # CAPL automation scripts
│   ├── ResponderNode.can   # Simulated ECU responding to UDS requests
│   ├── TesterNode.can      # Tester ECU coordinating diagnostics
│   └── TestManager.can     # Reusable test orchestration utilities
├── docs/
│   ├── logs/               # Default log output directory (CAPL writes here)
│   └── reports/            # Generated summaries and plots (Python script)
├── python/
│   └── post_process.py     # Post-processing and reporting helper script
├── templates/
│   └── report_template.md  # Markdown template for manual/automated reports
└── README.md               # Project documentation
```

## System Architecture

```text
+---------------------------------------------------------------+
|                             CANoe                            |
|                                                               |
|  +------------------+        CAN CH1       +----------------+ |
|  | TesterNode (CAPL)|--------------------->|ResponderNode   | |
|  |  - orchestrates  |<---------------------| (CAPL ECU)     | |
|  |  - sends UDS req |                     |  - handles UDS  | |
|  |  - logs results  |                     |  - simulates    | |
|  +------------------+                     |    ECU states   | |
|            |                              +----------------+ |
|            v                                       ^          |
|      +---------------+                             |          |
|      | TestManager   |-----------------------------+          |
|      |  - definitions|   environment variables, timers        |
|      |  - watchdog   |                                       |
|      +---------------+                                       |
+---------------------------------------------------------------+
```

## Features
- Simulation of common UDS diagnostic services: 0x10, 0x22, 0x2E, 0x31, 0x3E
- Automated execution of configurable test cases with watchdog monitoring
- Response validation and categorized logging (PASS/FAIL/ERROR)
- Environment variable usage for log directory, test filtering, and session IDs
- Timers used for pacing requests, heartbeat generation, and timeouts
- Python-based log post-processing (CSV, JSON, optional matplotlib plots)
- Report template to streamline documentation of validation results

## Prerequisites
- Vector CANoe 17 or newer with CAPL support
- Python 3.9+ for optional post-processing utilities
- Optional: `matplotlib` Python package for generating plots

## Setup Instructions
1. Clone or download this repository to a workspace accessible by CANoe.
2. Ensure the directory structure remains intact; the CANoe configuration references
   relative paths for CAPL scripts, logs, and templates.
3. (Optional) Create the directories `docs/logs` and `docs/reports` if they do not
   exist. They are included in the repository but must be writable by CANoe.

## Importing the Project into CANoe
1. Launch CANoe and select **File > Open Configuration...**
2. Browse to `canoe/ValidationScenario.cfg`
3. When prompted, allow CANoe to resolve relative paths to CAPL scripts and the DBC file
4. Verify the network hardware is set to **Simulation** mode (no hardware required)

## Running the Validation
1. Start the measurement in CANoe. Both CAPL nodes (Tester and Responder) will compile
   and run automatically.
2. Observe the Trace window for UDS request/response pairs (`TesterDiagReq` and
   `ResponderDiagRsp`).
3. The Test Manager will iterate through all configured test cases, validate responses,
   and store results in `docs/logs/validation_results.log`.
4. Once all tests complete, the tester node stops automatically and the summary
   row is appended to the log file.

## Post-Processing and Reporting
1. Install optional dependencies if desired:
   ```bash
   pip install matplotlib
   ```
2. Execute the post-processing script:
   ```bash
   python python/post_process.py
   ```
3. Review generated artifacts in `docs/reports/`:
   - `summary.json` for structured data exchange
   - `summary.csv` for spreadsheets or dashboards
   - `result_chart.png` for a quick graphical overview (if matplotlib installed)

## Extending Test Cases
- Modify `capl/TestManager.can` to add, remove, or parameterize test cases. Each
  test case is defined with expected positive response values, timeout, and delay.
- For richer traceability, consider loading test cases from XML or JSON using CAPL's
  file I/O routines and mapping them to requirement IDs.
- Add new diagnostic services by extending `ResponderNode.can` to emulate additional
  UDS services and update the test manager expectations accordingly.
- Implement negative test cases by specifying expected negative response codes
  (`0x7F`) and verifying NRC values.

## Logging and Traceability
- Each log entry contains timestamp, test case name, service ID, expected values,
  actual values, and status flag.
- Summary entries aggregate pass/fail/error counts. These values can be linked to
  requirement IDs in external requirement management tools for ASPICE compliance.

## Screenshots
- Capture CANoe measurement overview and trace window screenshots to illustrate
  execution results and place them in `docs/`.
- Example placeholders:
  - `docs/screenshots/measurement_overview.png`
  - `docs/screenshots/trace_window.png`

## License
This project is released under the MIT License. Refer to the `LICENSE` section below.

## Credits
- Vector CANoe/CAPL product documentation for API references
- ISO 14229 (UDS) for diagnostic service specifications

## License Text
```
MIT License

Copyright (c) 2024 ECU Validation Framework

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
