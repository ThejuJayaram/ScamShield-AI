
import pandas as pd
from pathlib import Path

# Dataset location
dataset_path = (
    Path(__file__).parent.parent
    / "data"
    / "raw"
    / "PhiUSIIL_Phishing_URL_Dataset.csv"
)

print("=" * 60)
print("SCAMSHIELD AI - DATASET INSPECTION")
print("=" * 60)

# Read the CSV dataset
df = pd.read_csv(dataset_path, low_memory=False)

# Dataset dimensions
print("\n1. DATASET INFORMATION")
print("Total rows:", df.shape[0])
print("Total columns:", df.shape[1])

# Display all column names
print("\n2. COLUMN NAMES")
for column in df.columns:
    print("-", column)

# Display data types
print("\n3. DATA TYPES")
print(df.dtypes.to_string())

# Display sample records
print("\n4. FIRST 5 RECORDS")
print(df.head().to_string(max_cols=10))

# Check missing values
print("\n5. MISSING VALUES")
print(df.isnull().sum().to_string())

# Find possible target columns
print("\n6. POSSIBLE LABEL COLUMNS")
for column in df.columns:
    if "label" in column.lower() or "class" in column.lower():
        print("\nColumn:", column)
        print(df[column].value_counts(dropna=False))

print("\n" + "=" * 60)
print("DATASET INSPECTION COMPLETED")
print("=" * 60)
