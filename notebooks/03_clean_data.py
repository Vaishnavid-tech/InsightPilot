from pathlib import Path
import pandas as pd

out = Path("data/processed")
out.mkdir(exist_ok=True)

zip_types = {
    "customer_zip_code_prefix": str,
    "seller_zip_code_prefix": str,
    "geolocation_zip_code_prefix": str,
}

for file in Path("data/raw").glob("*.csv"):
    df = pd.read_csv(file, dtype=zip_types)
    before = len(df)

    # 1. convert date columns from text to datetime
    for col in df.columns:
        if col.endswith(("_date", "_timestamp", "_at")):
            df[col] = pd.to_datetime(df[col])

    # 2. fix products: spelling and blank categories
    if file.name == "olist_products_dataset.csv":
        df.columns = df.columns.str.replace("lenght", "length")
        df["product_category_name"] = df["product_category_name"].fillna("unknown")

    # 3. remove repeated location rows
    if file.name == "olist_geolocation_dataset.csv":
        df = df.drop_duplicates()

    df.to_csv(out / file.name, index=False)
    print(file.name, before, "->", len(df))

print("Done")