import pandas as pd
from sqlalchemy import create_engine, text
import os

DB_STRING = os.getenv("DB_STRING", "postgresql://postgres@localhost:5432/sales_analytics")

def load_and_clean(path):
    df = pd.read_csv(path)

    print(f"Rows loaded: {len(df)}")
    print(f"Duplicates: {df.duplicated().sum()}")

    df = df.drop_duplicates()

    # Fill missing discount with 0
    df["discount"] = df["discount"].fillna(0.0)

    print(f"Rows after cleaning: {len(df)}")
    return df

def engineer_features(df):
    df["total_price"] = round(
        df["quantity"] * df["unit_price"] * (1 - df["discount"]), 2
    )
    df["order_date"] = pd.to_datetime(df["order_date"])
    df["order_month"] = df["order_date"].dt.month
    df["order_quarter"] = df["order_date"].dt.quarter
    df["is_weekend"] = df["order_date"].dt.weekday.isin([5, 6]).astype(int)

    return df

def load_to_postgres(df, table_name="sales"):
    engine = create_engine(DB_STRING)

    with engine.connect() as conn:
        conn.execute(text(f"DROP TABLE IF EXISTS {table_name} CASCADE"))
        conn.commit()

    df.to_sql(table_name, engine, index=False, method="multi")

    with engine.connect() as conn:
        result = conn.execute(text(f"SELECT COUNT(*) FROM {table_name}"))
        print(f"Rows in PostgreSQL {table_name}: {result.scalar()}")

    engine.dispose()

if __name__ == "__main__":
    df = load_and_clean("raw_sales.csv")
    df = engineer_features(df)
    load_to_postgres(df)
    print("Pipeline complete.")