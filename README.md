
# Vehicle Rental Management System

**Python | SQLite | Data Analytics | Machine Learning**

An academic software development project created as part
of the Computer Science program at UNIESP.

Originally designed as a vehicle rental management system,
the project was expanded to explore database persistence,
business automation, document generation, data analytics,
interactive dashboards, and Machine Learning.

## Project Objectives

- Develop a functional vehicle rental management system.
- Apply programming and software engineering fundamentals.
- Implement relational database persistence.
- Automate document generation and data exports.
- Explore business analytics and predictive modeling.

## Technology Stack

| Technology | Application |
|---|---|
| Python | Application logic and business rules |
| SQLite | Relational database persistence |
| ReportLab | PDF receipt generation |
| CSV | Structured data export |
| Pandas | Data processing and analytics |
| NumPy | Numerical computations |
| Streamlit | Interactive dashboard |
| Scikit-learn | Machine Learning experiment |
| Matplotlib | Data visualization |
| Git | Version control |

## Core Features

- Vehicle registration and availability management.
- Customer and employee registration.
- Rental registration and pricing calculations.
- Mandatory insurance and rental discounts.
- Vehicle return management.
- SQLite database persistence.
- Automated PDF receipt generation.
- CSV export and management reports.
- Exploratory data analysis.
- Interactive Streamlit dashboard.
- Experimental rental demand forecasting.

## Business Rules

Insurance is calculated at 25% of the rental price.

### Rental Discounts

| Rental Duration | Discount |
|---|---:|
| Up to 5 days | 0% |
| 6 to 15 days | 5% |
| 16 to 30 days | 10% |
| More than 30 days | 20% |

The application allows configuration of whether the
discount applies to the rental price or to the total
including insurance.

## Project Demonstration

### Management Dashboard

Interactive dashboard developed with Streamlit and Pandas,
providing financial indicators, filters, and rental analytics.

![Management Dashboard](assets/screenshots/04-dashboard.png)

### Machine Learning Experiment

Comparison between observed values, Random Forest predictions,
and a simple baseline model.

![Machine Learning Experiment](assets/screenshots/05-Machine-Learning.png)

The experiment uses synthetic data and does not represent
a commercially validated forecasting system.

### Additional Demonstrations

- [Application Main Menu](assets/screenshots/01-menu-principal.png)
- [Rental and Pricing Calculations](assets/screenshots/02-locacao.png)
- [Generated PDF Receipt](assets/screenshots/03-comprovante-pdf.png)
- [14 Automated Tests Passed](assets/screenshots/06-testes.png)

These screenshots document the original Portuguese version.

## Repository Structure

```text
main.py
menu.py
rental_service.py
storage.py
pdf_receipt.py
csv_export.py
data_analysis.py
demand_forecasting.py
dashboard.py
tests/
notebooks/
spreadsheets/
assets/
requirements.txt
README.md
```

## Getting Started

### Create a Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Run the Application

```bash
python main.py
```

### Launch the Dashboard

```bash
python -m streamlit run dashboard.py
```

Export rental records to CSV through the main application
before accessing the operational dashboard.

### Run Automated Tests

```bash
python -m unittest discover -s tests -v
```

## Data Analytics

The analytics module uses Pandas to calculate:

- Total rental transactions.
- Contracted rental values.
- Insurance and discount amounts.
- Average rental duration.
- Vehicle model rankings.
- Monthly performance indicators.

Contracted values do not necessarily represent
payments received.

## Machine Learning

An educational monthly rental demand forecasting
experiment was developed using Random Forest Regressor.

The model explores historical observations, moving
averages, and trend-related features.

Predictions are evaluated using Mean Absolute Error (MAE)
and compared against a simple baseline model.

All demonstration data is synthetic. The experiment
does not establish real-world predictive performance.

## Privacy

Local databases, customer receipts, and operational
reports are excluded from the public repository.

Demonstration datasets are fictional.

## Academic Context

This individual project was developed as part of the
Introduction to Programming course within the Computer
Science program at UNIESP.

It demonstrates the practical integration of programming,
data structures, database management, modular software
design, and data analysis.

## Limitations

- Educational application, not production-ready software.
- Synthetic data used in the forecasting experiment.
- Further validation is required before operational use.
- Real-world forecasting requires representative
  historical data and additional model evaluation.

## Author

**Alysson Henrique Patrício da Silva**

Computer Science Student | Academic Teaching Assistant

Machine Learning · Artificial Intelligence · Applied Mathematics

[GitHub](https://github.com/PatricioSva) |
[LinkedIn](https://www.linkedin.com/in/alysson-henrique-patrício-da-silva-596657449/)


## Additional Learning Materials

- [Exploratory Data Analysis Notebook](notebooks/rental_data_analysis.ipynb)
- [Demand Forecasting Notebook](notebooks/rental_demand_forecasting.ipynb)
- [Excel Demonstration Dashboard](spreadsheets/Rental_Demand_Dashboard_DEMO.xlsx)

## Machine Learning Reference Results

The main forecasting module was evaluated using
126 synthetic observations across three vehicle models.

| Vehicle | Random Forest MAE | Baseline MAE | Forecast |
|---|---:|---:|---:|
| Fiat Argo | 2.7812 | 4.3333 | 18.49 |
| Chevrolet Onix | 4.9507 | 3.8333 | 20.58 |
| Hyundai HB20 | 4.7394 | 2.8333 | 17.03 |

The forecast corresponds to July 2026, following
the synthetic historical dataset.

Random Forest outperformed the baseline in only
one of the three experiments.

These results demonstrate the importance of baseline
comparison and critical model evaluation.

## Development Dependencies

To reproduce notebook validation and workbook processing:

```bash
python -m pip install -r requirements-dev.txt
```

## Internationalization

- English application interface and source identifiers.
- Standardized SQLite schema and CSV exports.
- English PDF receipts and management reports.
- Internationalized analytics and forecasting notebooks.
- English demonstration workbook.
- Regression and integration testing.

The original Portuguese screenshots document an
earlier version of the project.

Local databases and generated operational reports
must remain private.


## Internationalized Version

### Application Menu

![English application menu](assets/screenshots/07-menu-english.png)

### Automated Tests

![Automated tests](assets/screenshots/08-unit-tests-english.png)
