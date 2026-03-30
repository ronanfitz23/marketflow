import io
import os
import boto3
import pandas as pd
import yfinance as yf
import psycopg2

from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

def pull_stock_data(ticker: str) -> pd.DataFrame:
    data = yf.download(
        tickers=ticker,
        period="30d",
        interval="1d"
    )
    data.columns = data.columns.droplevel(1)
    return data

def upload_to_s3(df: pd.DataFrame, ticker: str) -> None:
    s3_client = boto3.client('s3')

    buffer = io.BytesIO()
    df.to_parquet(buffer, index=True)
    buffer.seek(0)

    today = datetime.today()
    print(type(today))
    print(today)
    bucket_name = os.environ.get("S3_BUCKET_NAME")
    if not bucket_name:
        raise ValueError("S3_BUCKET_NAME environment variable is not set")

    key = f"raw/stocks/symbol={ticker}/year={today.year}/month={today.month:02d}/day={today.day:02d}/data.parquet"
    s3_client.upload_fileobj(buffer, bucket_name, key)

def load_to_rds(df: pd.DataFrame, ticker: str) -> None:
    try:
        conn = psycopg2.connect(
            host=os.environ.get("DB_HOST"),
            port=os.environ.get("DB_PORT"),
            dbname=os.environ.get("DB_NAME"),
            user=os.environ.get("DB_USER"),
            password=os.environ.get("DB_PASSWORD")
        )
    except Exception as e:
        raise ConnectionError(f"Database connection failed: {e}")
    
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS stg_stock_prices (
            date DATE,
            ticker VARCHAR(10),
            volume BIGINT,
            open NUMERIC,
            close NUMERIC,
            high NUMERIC,
            low NUMERIC,
            PRIMARY KEY (date, ticker)
        );
    """)
    conn.commit()
    
    try:
        for row in df.itertuples():
            cur.execute("""
                INSERT INTO stg_stock_prices 
                    (date, ticker, volume, open, close, high, low) 
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (row.Index, ticker, row.Volume, row.Open, row.Close, row.High, row.Low))
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise RuntimeError(f"Error inserting data: {e}")
    finally:
        conn.close() 

def main():
    df = pull_stock_data("AAPL")
    upload_to_s3(df, "AAPL")
    load_to_rds(df, "AAPL")

if __name__ == "__main__":
    main()