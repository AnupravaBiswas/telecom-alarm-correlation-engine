# Telecom Alarm Correlation & Root Cause Analysis Engine

A production-ready Python project for processing telecom alarm data, correlating
related alarms, identifying likely root causes, and persisting results for
analytics and dashboarding.

The project uses pandas for data processing, SQLite for persistence, pytest for
unit testing, and a modular clean-architecture-inspired layout that separates
ETL, cleaning, correlation, root cause detection, database access, and dashboard
assets.

## Project Overview

Telecom networks generate high volumes of alarms across sites, vendors,
technologies, and regions. This engine provides a practical foundation for
alarm analytics by:

- Reading raw alarm records from CSV
- Validating and cleaning alarm data
- Detecting parent-child alarm relationships using rule-based correlation
- Classifying critical alarms as root causes, correlated alarms, or independent
  alarms
- Persisting processed data into SQLite
- Providing SQL queries and a Power BI dashboard design for analysis

## Architecture Diagram

```mermaid
flowchart LR
    A["Raw alarms.csv"] --> B["ETL"]
    B --> C["Cleaned Alarm Data"]
    C --> D["Correlation Engine"]
    C --> E["Root Cause Detection"]
    D --> F["Correlated Alarms"]
    E --> G["Root Causes"]
    C --> H["SQLite Database"]
    F --> H
    G --> H
    H --> I["SQL Analytics"]
    H --> J["Power BI Dashboard"]
```

## Features

- CSV-based alarm ingestion
- Required-column validation
- Missing-value handling
- Timestamp conversion and chronological sorting
- Duplicate alarm removal
- Rule-based alarm correlation within a 10-minute window
- Root cause classification for critical alarms
- SQLite persistence with indexed alarm fields
- SQL query pack for operational reporting
- Power BI dashboard design with visualization-level SQL
- pytest unit tests with coverage enforcement above 80%
- Logging-enabled processing modules

## Installation

### Prerequisites

- Python 3.12
- pip
- SQLite-compatible client or Power BI SQLite connector, if dashboarding

### Setup

```bash
git clone <repository-url>
cd telecom-alarm-rca
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
pip install -r requirements.txt
```

macOS/Linux:

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

### Run ETL

```bash
python -c "from src.etl import run_etl; run_etl()"
```

This reads:

```text
data/alarms.csv
```

And writes:

```text
output/processed_alarms.csv
```

### Run Correlation

```bash
python -c "import pandas as pd; from src.correlate import correlate_alarms; df = pd.read_csv('output/processed_alarms.csv'); print(correlate_alarms(df).head())"
```

### Run Root Cause Detection

```bash
python -c "import pandas as pd; from src.root_cause import identify_root_cause; df = pd.read_csv('output/processed_alarms.csv'); identify_root_cause(df)"
```

This writes:

```text
output/root_causes.csv
```

### Initialize SQLite Database

```bash
python -c "import pandas as pd; from src.correlate import correlate_alarms; from src.root_cause import identify_root_cause; from src.database import initialize_database; alarms = pd.read_csv('output/processed_alarms.csv'); correlations = correlate_alarms(alarms); roots = identify_root_cause(alarms); initialize_database(alarms, correlations, roots)"
```

This creates:

```text
data/telecom_alarm_rca.db
```

### Run Tests

```bash
pytest
```

The test suite is configured to fail if coverage drops below 80%.

## Sample Output

### Processed Alarm Record

```text
Timestamp,Site_ID,Technology,Alarm_Name,Severity,Vendor,Region
2026-06-01 03:05:11,SITE-0077,4G,Cell Down,Major,Nokia,South
```

### Correlated Alarm Output

```text
Site,Parent Alarm,Child Alarm,Correlation Time
SITE-0006,Power Failure,Battery Low,0 days 00:02:19
```

### Root Cause Output

```text
Timestamp,Site,Alarm Name,Severity,Classification
2026-06-03 02:22:26,SITE-0004,BBU Failure,Critical,Root Cause
```

## Folder Structure

```text
telecom-alarm-rca/
|-- data/
|   |-- alarms.csv
|   `-- telecom_alarm_rca.db
|-- output/
|   |-- processed_alarms.csv
|   `-- root_causes.csv
|-- src/
|   |-- __init__.py
|   |-- etl.py
|   |-- clean_data.py
|   |-- correlate.py
|   |-- root_cause.py
|   |-- database.py
|   `-- utils.py
|-- tests/
|   |-- conftest.py
|   |-- test_clean_data.py
|   |-- test_correlation.py
|   |-- test_database.py
|   |-- test_etl.py
|   |-- test_project_skeleton.py
|   `-- test_root_cause.py
|-- notebooks/
|-- dashboard/
|   `-- POWER_BI_DASHBOARD_DESIGN.md
|-- sql_queries.sql
|-- pytest.ini
|-- requirements.txt
|-- main.py
`-- README.md
```

## Technologies

- Python 3.12
- pandas
- SQLite
- pytest
- pytest-cov
- Power BI
- SQL
- Logging

## SQL Analytics

Reusable SQL queries are available in:

```text
sql_queries.sql
```

Included query categories:

- Top 10 Root Causes
- Most Frequent Alarm
- Critical Alarm Trend
- Vendor-wise Alarm Count
- Technology-wise Alarm Count
- Region-wise Alarm Count
- Worst Performing Sites

## Power BI Dashboard

The dashboard design is available in:

```text
dashboard/POWER_BI_DASHBOARD_DESIGN.md
```

Dashboard pages:

- Overview
- Root Cause Analysis
- Alarm Trend
- Site Health
- Vendor Analysis
- Technology Analysis

## Screenshots

### Overview

![Overview](dashboard/screenshots/overview.png)

### Root Cause Analysis

![Root Cause Analysis](dashboard/screenshots/root-cause-analysis.png)

### Alarm Trend

![Alarm Trend](dashboard/screenshots/alarm-trend.png)

### Site Health

![Site Health](dashboard/screenshots/site-health.png)

### Vendor Analysis

![Vendor Analysis](dashboard/screenshots/vendor-analysis.png)

### Technology Analysis

![Technology Analysis](dashboard/screenshots/technology-analysis.png)

## Future Enhancements

- Add anomaly detection for unusual alarm bursts
- Introduce configurable correlation rules using YAML or JSON
- Add SLA and MTTR calculations
- Persist correlation run metadata
- Build a Streamlit or FastAPI interface
- Add Docker support
- Add CI workflow for linting, tests, and coverage
- Integrate with live OSS/NMS alarm feeds
- Add Power BI `.pbix` template packaging

## License

This project is provided under the MIT License. Add a `LICENSE` file before
publishing the repository.

## Author

Anupr
