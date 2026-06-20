# Parking Site Exploratory Data Analysis System

An interactive command-line Python application developed by a small dataset to perform comprehensive Exploratory Data Analysis (EDA) on structured parking infrastructure records. Built using procedural, top-down software design paradigms, this system features data integrity verification, automated record filtering, tracking of performance indicators, and crash-proof input validation.

## 🚀 Key Features

- **Dynamic Data Validation Engine:** Screens ingested plaintext data using an active validation loop, reporting custom parsing errors line-by-line while safeguarding memory buffers against layout corruptions.
- **Licence Plate History Finder:** Extracts and formats unique vehicle listings automatically into uppercase, providing users with searchable histories sorted chronologically.
- **Hourly Peak Traffic Visualizer:** Computes arrival frequency arrays across 24-hour cycles, isolating peak traffic windows.
- **Indexed Daily Revenue Engine:** Eliminates user input formatting friction by mapping unique calendar dates to dynamic serial index menus for single-stroke arithmetic selection.
- **Temporal Duration Analyzer:** Translates complex timestamps into net minutes to evaluate system-wide average vehicle stay metrics formatted as clear, human-readable elapsed hour intervals.


## 💻 System Constraints

- **Allowed Standard Libraries:** Restricted exclusively to `operator` and standard operating system paths (`os`).
- **Data Format Rules:** Each data entry must conform to the vertical pipe (`|`) layout standard:
  ```text
  Licence Plate (starts with Z) | Date (yyyy/mm/dd) | Check-In (HHMM) | Check-Out (HHMM) | Spot ID | Fee Paid