import os
from dotenv import load_dotenv
from kaggle.api.kaggle_api_extended import KaggleApi

import duckdb
import pandas as pd
from pathlib import Path

def download_data():
    # Load environment variables from .env file
    load_dotenv()

    # Define the dataset and file to download
    dataset = 'arunjathari/bostonhousepricedata'
    target_dir = os.path.join("data","raw")

    # ensure directory exists
    os.makedirs(target_dir, exist_ok=True)

    # authenticate with Kaggle API
    api = KaggleApi()
    api.authenticate()

    # download and unzip
    print(f"Downloading dataset{dataset} to {target_dir}...")
    api.dataset_download_files(dataset, path=target_dir, unzip=True)
    print(f"Successfully downloaded file from {dataset}.")


# --- paths
raw_data = Path("data/raw/Boston-house-price-data.csv")
staging_path = Path("data/staging/boston_housing_data.parquet")
db_path = Path("warehouse/boston_housing.duckdb")

# --- read raw data
def ingest_raw() -> pd.DataFrame:
    '''reads raw csv data and returns a pandas dataframe'''
    df = pd.read_csv(raw_data)
    print(f"[ingest_raw] loaded {len(df)} rows, {len(df.columns)} columns")
    print(f"[ingest_raw] columns: {list(df.columns)}")
    return df
def save_to_staging(df: pd.DataFrame) -> None:
    '''saves the dataframe to a parquet file in the staging layer'''
    staging_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(staging_path, index=False)
    print(f"[ingest_raw] saved dataframe to staging at {staging_path}")

def load_to_warehouse(df: pd.DataFrame) -> None:
    '''loads the staged data into a DuckDB warehouse.'''
    conn = duckdb.connect(database=db_path, read_only=False)
    conn.execute("DROP TABLE IF EXISTS boston_housing")
    conn.execute(f"CREATE TABLE IF NOT EXISTS boston_housing AS SELECT * FROM '{staging_path}'")
    count = conn.execute("SELECT COUNT(*) FROM boston_housing").fetchone()[0]
    conn.close()
    print(f"[load_to_warehouse] loaded {count} rows from {staging_path} into DuckDB at {db_path}")
   
if __name__=="__main__":
    download_data()
    df = ingest_raw()
    save_to_staging(df)
    load_to_warehouse(df)
    print("[ingest] data ingestion complete.")