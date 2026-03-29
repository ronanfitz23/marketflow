import io
import os
import boto3
import pandas as pd
import yfinance as yf

from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

def pull_stock_data(ticker: str) -> pd.DataFrame:
    data = yf.download(
        tickers=ticker,
        period="30d",
        interval="1d"
    )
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

def main():
    df = pull_stock_data("AAPL")
    upload_to_s3(df, "AAPL")

if __name__ == "__main__":
    main()