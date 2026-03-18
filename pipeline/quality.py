import pandas as pd
import duckdb
from pathlib import Path

db_path = Path('warehouse/boston_housing.duckdb')

def load_clean_data()-> pd.DataFrame:
    '''loads the cleaned data from DuckDB WAREHOUSE'''
    conn = duckdb.connect(database = db_path,read_only=True)
    df = conn.execute("SELECT * FROM boston_housing_clean").df()
    conn.close()
    return df

def check_nulls(df:pd.DataFrame)-> pd.DataFrame:
    '''fail if there are nulls in the critical columns'''
    critical_cols = ['crime_rate', 'avg_rooms', 'median_house_value']
    null_counts = df[critical_cols].isnull().sum()
    failures = null_counts[null_counts > 0]

    if not failures.empty:
        print(f"[quality] Fail - nulls detected:\n{failures}")
        return False
    
    print("[quality] Pass - no nulls in critical columns")
    return True

def check_range(df:pd.DataFrame) -> pd.DataFrame:
    '''Fail if any values are out of expected ranges'''
    rules = {
        'crime_rate': (0, 100),
        'avg_rooms': (0, 20),
        'median_house_value': (0, 100),
        'lower_status_pct': (0, 100)
    }

    passed = True
    for col, (min_val,max_val) in rules.items():
        out_of_range = df[(df[col]< min_val) | (df[col]> max_val)]

        if not out_of_range.empty:
            print(f"[quality] Fail - out of range values in {col} (should be between {min_val} and {max_val}):\n{out_of_range[[col]]}")
            passed = False
        else:
            print(f"[quality] Pass - all values in {col} are within expected range")
    return passed
def check_row_count(df:pd.DataFrame,expected_count:int = 506) -> bool:
    '''Fail if row count doesnt match expected'''
    if len(df) != expected_count:
        print(f"[quality] Fail - expected {expected_count} rows but found {len(df)}")
        return False
    
    print(f"[quality] Pass - row count matches expected {expected_count}")
    return True

def run_quality_checks(df:pd.DataFrame) -> None:
    '''Run all quality checks and raise if any fail'''
    results = [
        check_nulls(df),
        check_range(df),
        check_row_count(df)
    ]

    if not all(results):
        raise ValueError("[quality] Data quality checks failed. See logs for details.")
    
    print("[quality] All data quality checks passed successfully.")

if __name__ == "__main__":
    df = load_clean_data()
    run_quality_checks(df)
