import io
import os
import boto3
import pandas as pd
import yfinance as yf

from sqlalchemy import create_engine, text
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()


def pull_stock_data(ticker: str, date: datetime) -> pd.DataFrame:
    today = date.date()
    yesterday = today - timedelta(days=1)
    data = yf.download(tickers=ticker, start=yesterday, end=today)
    data.columns = data.columns.droplevel(1)
    return data


def create_s3_path(ticker: str, date: datetime) -> str:
    key = f"raw/stocks/symbol={ticker}/year={date.year}/month={date.month:02d}/day={date.day:02d}/data.parquet"

    return key


def load_to_s3(ticker: str, date: datetime) -> None:
    s3_client = boto3.client("s3")

    df = pull_stock_data(ticker=ticker, date=date)

    buffer = io.BytesIO()
    df.to_parquet(path=buffer, index=True)
    buffer.seek(0)

    bucket_name = os.environ.get(key="S3_BUCKET_NAME")
    if not bucket_name:
        raise ValueError("S3_BUCKET_NAME environment variable is not set")

    key = create_s3_path(ticker=ticker, date=date)
    s3_client.upload_fileobj(buffer, bucket_name, key)
    print(f"File uploaded to {bucket_name}/{key} completed")


def load_from_s3_to_rds(ticker: str, date: datetime) -> None:
    s3_client = boto3.client("s3")
    key = create_s3_path(ticker=ticker, date=date)
    bucket_name = os.environ.get("S3_BUCKET_NAME")
    if not bucket_name:
        raise ValueError("S3_BUCKET_NAME environment variable is not set")

    obj = s3_client.get_object(Bucket=bucket_name, Key=key)
    df = pd.read_parquet(io.BytesIO(obj["Body"].read()))
    df["ticker"] = ticker

    try:
        db_url = (
            f"postgresql+psycopg2://"
            f"{os.environ.get('DB_USER')}:{os.environ.get('DB_PASSWORD')}"
            f"@{os.environ.get('DB_HOST')}:{os.environ.get('DB_PORT')}"
            f"/{os.environ.get('DB_NAME')}"
        )
        engine = create_engine(db_url)
        conn = engine.connect()
    except Exception as e:
        raise ConnectionError(f"Database connection failed: {e}")

    try:
        conn.execute(
            text("""
            INSERT INTO raw_stock_prices (date, ticker, open, high, low, close, volume)
            VALUES (:date, :ticker, :open, :high, :low, :close, :volume)
            ON CONFLICT (date, ticker) DO NOTHING
        """),
            df.to_dict(orient="records"),
        )
        conn.commit()
        print(f"Loaded {ticker} data for {date.date()} into RDS")
    except Exception as e:
        conn.rollback()
        raise RuntimeError(f"Error inserting to the DB: {e}")
    finally:
        conn.close()


def main(ticker: str, date: datetime):
    load_to_s3(ticker=ticker, date=date)
    load_to_rds(ticker=ticker, date=date)


if __name__ == "__main__":
    main(ticker="AAPL", date=datetime.today())
