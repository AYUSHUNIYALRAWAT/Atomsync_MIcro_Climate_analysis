
# AtmoSync: Micro-Climate Arbitrage Analytics

## Project Overview

AtmoSync is a Data Engineering and Data Analytics project
designed to monitor environmental conditions inside
agricultural goods shipping containers.

The system analyzes temperature, humidity, and vibration
data to identify potential spoilage risks during transportation.

It also compares commodity prices across different markets
to help traders identify whether rerouting agricultural
shipments to alternative markets could improve profitability.

## Project Objectives

- Monitor temperature, humidity, and vibration.
- Identify environmental changes during transportation.
- Analyze potential agricultural spoilage risks.
- Predict spoilage risk using machine learning.
- Analyze commodity market prices.
- Compare original and alternative markets.
- Support data-driven rerouting decisions.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Data Processing | Pandas, NumPy |
| Visualization | Matplotlib, Seaborn, Plotly |
| Machine Learning | Scikit-learn |
| Dashboard | Streamlit |
| Database | SQLite, SQLAlchemy |
| API Integration | Requests |
| Testing | Pytest |
| Version Control | Git, GitHub |

## Project Structure

```text
Atomsync_Micro_Climate_analysis/
│
├── analytics/
│   ├── environmental_analysis.py
│   ├── exploratory_analysis.py
│   ├── market_analysis.py
│   ├── rerouting_analysis.py
│   └── spoilage_risk.py
│
├── AtmoSync_Raw_Dataset/
│   ├── processed/
│   └── curated/
│
├── data_engineering/
├── database/
├── ingestion/
│
├── models/
│   ├── model_utils.py
│   ├── risk_scoring.py
│   └── spoilage_prediction.py
│
├── dashboard/
│   ├── app.py
│   ├── pages/
│   └── components/
│
├── reports/
│   └── project_reports/
│
├── tests/
│   ├── __init__.py
│   ├── test_cleaning.py
│   ├── test_validation.py
│   └── test_risk.py
│
├── requirements.txt
├── README.md
└── main.py
```

## Dataset Description

The project works with the following datasets:

1. containers_raw.csv
   - Container information and shipment details.

2. sensor_events_raw.csv
   - Temperature, humidity, and vibration readings.

3. weather_raw.csv
   - External weather conditions.

4. commodity_market_prices_raw.csv
   - Agricultural commodity market prices.

5. market_routes_raw.csv
   - Transportation routes between markets.

## Project Workflow

### Phase 1: Data Ingestion
Collect environmental, weather, market, and route data.

### Phase 2: Data Engineering
Clean, validate, transform, and prepare datasets.

### Phase 3: Data Analytics
Perform exploratory, environmental, market, and rerouting analysis.

### Phase 4: Machine Learning
Estimate spoilage risk and generate risk scores.

### Phase 5: Dashboard
Display environmental conditions, risk levels, market
comparisons, and rerouting insights.

### Phase 6: Reporting
Generate analytical reports and project findings.

## Installation

Clone the repository:

```bash
git clone https://github.com/AYUSHUNIYALRAWAT/Atomsync_MIcro_Climate_analysis.git
```

Move into the project directory:

```bash
cd Atomsync_MIcro_Climate_analysis
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate the environment on Windows:

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Running the Project

Run the main application:

```bash
python main.py
```

Check the project structure:

```bash
python main.py --check
```

Launch the dashboard:

```bash
python main.py --dashboard
```

## Testing

Run the test suite:

```bash
pytest tests/
```

## Expected Outputs

- Cleaned and processed datasets.
- Environmental analysis results.
- Spoilage risk scores.
- Market price comparisons.
- Alternative market recommendations.
- Interactive analytical dashboard.
- Project reports.

## Important Note

Spoilage risk thresholds must be validated for the
specific commodity, packaging, storage conditions,
and transportation requirements.

Machine learning predictions are decision-support
outputs and should not be treated as guaranteed
spoilage assessments.

## Project Category

Data Engineering + Data Analytics + Machine Learning

## Repository

GitHub:
https://github.com/AYUSHUNIYALRAWAT/Atomsync_MIcro_Climate_analysis.git
