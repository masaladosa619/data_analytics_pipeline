# E-Commerce Sales Analytics Pipeline

Generate synthetic e-commerce data, clean and transform it through a pandas pipeline, load into PostgreSQL, and explore via Jupyter with SQL queries.

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python)
![pandas](https://img.shields.io/badge/pandas-2.1-150458?logo=pandas)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql)
![Jupyter](https://img.shields.io/badge/Jupyter-F37626?logo=jupyter)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-333333)

```
                           ┌──────────────────┐
                           │  data_gen.py      │
                           │  (faker + csv)    │
                           └────────┬─────────┘
                                    │ raw_sales.csv
                                    v
                           ┌──────────────────┐
                           │  pipeline.py      │
                           │  (pandas clean,   │
                           │   feature eng)    │
                           └────────┬─────────┘
                                    │ cleaned data
                                    v
                           ┌──────────────────┐
                           │  PostgreSQL       │
                           │  (sales table)    │
                           └────────┬─────────┘
                                    │ via SQLAlchemy
                                    v
                     ┌──────────────────────────┐
                     │  queries.sql     analysis │
                     │  (analytics SQL)  .ipynb  │
                     └──────────────────────────┘
```

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Make sure you have PostgreSQL running locally and create a database:

```bash
createdb sales_analytics
```

Update the connection string in `pipeline.py` if your PostgreSQL user/password/host differs from the default.

## Usage

```bash
# Step 1: Generate the synthetic dataset
python data_gen.py

# Step 2: Run the pipeline (clean, transform, load to PG)
python pipeline.py

# Step 3: Run queries against PostgreSQL
psql -d sales_analytics -f queries.sql

# Step 4: Launch the notebook
jupyter notebook analysis.ipynb
```

## Screenshots

<!-- TODO: add screenshots of notebook sections here -->

## What I Learned

Getting the data generation to produce realistic patterns (seasonality, regional differences) took more thought than I expected — faker alone gives you flat random data, you have to layer the trends on top yourself. The pipeline cleanup step feels simple in code but catches way more issues than you'd think on real data. Also learned that getting SQL window functions right the first time is rare, testing them against the pandas aggregations saved me a few times.