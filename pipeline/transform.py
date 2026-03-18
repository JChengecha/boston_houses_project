import duckdb
import pandas as pd
from pathlib import Path

db_path = Path('warehouse/boston_housing.duckdb')

#--- rename columns
column_mapping = {
    'CRIM': 'crime_rate',
    'ZN': 'residential_zone_pct',
    'INDUS': 'industrial_zone_pct',
    'CHAS': 'Charles_River_adjacent',
    'NOX': 'nitric_oxides_concentration',
    'RM': 'avg_rooms',
    'AGE': 'pre_1940_housing_pct',
    'DIS': 'distance_to_employment',
    'RAD': 'highway_accessibility_index',
    'TAX': 'property_tax_rate',
    'PTRATIO': 'pupil_teacher_ratio',
    'B': 'Black_pop_pct',
    'LSTAT': 'lower_status_pct',
    'MEDV': 'median_house_value'
}

#--- read from warehouse
def load_from_warehouse() -> pd.DataFrame:
    '''loads the data from the DuckDB warehouse and returns a pandas dataframe'''
    conn = duckdb.connect(database=db_path, read_only=True)
    df = conn.execute("SELECT * FROM boston_housing").df()
    conn.close()
    print(f"[load_from_warehouse] loaded {len(df)} rows, {len(df.columns)} columns")
    return df

def transform_data(df:pd.DataFrame)-> pd.DataFrame:
    '''Rename columns to more descriptive names'''
    df = df.rename(columns=column_mapping)

    # enforce correct data types
    df['Charles_River_adjacent'] = df['Charles_River_adjacent'].astype(bool)
    df['highway_accessibility_index'] = df['highway_accessibility_index'].astype(int)

    # derived feature: price band
    df['price_band'] = pd.cut(
        df['median_house_value'],
        bins=[0, 15, 30, 45, float('inf')],
        labels=['Low', 'Medium', 'High', 'Premium']
    )
    print(f"[transform_data] columns renamed, types enforced and added new price band feature")
    return df

def save_clean_data(df:pd.DataFrame) -> None:
    '''saves cleaned data back to DuckDB warehouse'''
    conn = duckdb.connect(database=db_path, read_only=False)
    conn.execute('DROP TABLE IF EXISTS boston_housing_clean')
    conn.execute('CREATE TABLE boston_housing_clean AS SELECT * FROM df')
    count = conn.execute('SELECT COUNT(*) FROM boston_housing_clean').fetchone()[0]
    conn.close()
    print(f'[save_clean_data] saved cleaned data with {count} rows to clean_boston_housing table in DuckDB warehouse')

if __name__ == "__main__":
    df = load_from_warehouse()
    df = transform_data(df)
    save_clean_data(df)
    print("Data transformation complete.")