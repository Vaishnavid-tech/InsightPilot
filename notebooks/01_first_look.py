from pathlib import Path
import pandas as pd

for file in Path("data/raw").glob("*.csv"):
    df = pd.read_csv(file)
    print("\n=====", file.name, "=====")
    print("Shape:", df.shape)
    print("Missing values:\n", df.isnull().sum())
    print("Duplicate rows:", df.duplicated().sum())