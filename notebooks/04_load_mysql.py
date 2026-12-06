from getpass import getpass
from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, String
from sqlalchemy.engine import URL

url = URL.create(
    "mysql+pymysql",
    username="root",
    password=getpass("MySQL password: "),
    host="localhost",
    port=3306,
    database="insightpilot",
    query={"charset": "utf8mb4"},
)
engine = create_engine(url)

for file in Path("data/processed").glob("*.csv"):
    header = pd.read_csv(file, nrows=0).columns
    zip_cols = {c: str for c in header if c.endswith("zip_code_prefix")}
    df = pd.read_csv(file, dtype=zip_cols)

    for col in df.columns:
        if col.endswith(("_date", "_timestamp", "_at")):
            df[col] = pd.to_datetime(df[col])

    # store text IDs and zip codes as VARCHAR
    types = {
        c: String(50) for c in df.columns
        if c.endswith(("_id", "zip_code_prefix"))
        and pd.api.types.is_string_dtype(df[c])
    }

    table = file.stem.replace("olist_", "").replace("_dataset", "")
    df.to_sql(table, engine, if_exists="replace", index=False,
              dtype=types, chunksize=5000)
    print(table, len(df), "rows loaded")

print("Done")