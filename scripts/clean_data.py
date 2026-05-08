import pandas as pd
import os

RAW_PATH = r"G:\sales-powerbi-project\data\raw\shoes_sales_dataset.csv"
OUT_PATH = r"G:\sales-powerbi-project\data\cleaned\shoes_sales_cleaned.csv"

df = pd.read_csv(RAW_PATH)

print(f"Loaded {len(df)} rows")

# ── 1. Fix data types ─────────────────────────────────────────────────────────
df["Date"] = pd.to_datetime(df["Date"])
df["Sale_ID"] = df["Sale_ID"].astype(str).str.strip()

# ── 2. Standardize text columns ───────────────────────────────────────────────
text_cols = ["Brand", "Shoe_Type", "Color", "Sales_Channel"]
for col in text_cols:
    df[col] = df[col].astype(str).str.strip().str.title()

# Keep country names clean but preserve known abbreviations
df["Country"] = df["Country"].astype(str).str.strip()
country_fix = {"Usa": "USA", "Uk": "UK", "Uae": "UAE"}
df["Country"] = df["Country"].str.title().replace(country_fix)

# ── 3. Remove duplicates ──────────────────────────────────────────────────────
before = len(df)
df.drop_duplicates(inplace=True)
print(f"Removed {before - len(df)} duplicate rows")

# ── 4. Drop rows with missing critical values ─────────────────────────────────
df.dropna(subset=["Sale_ID", "Date", "Revenue_USD", "Units_Sold"], inplace=True)

# ── 5. Fix negative or zero values ───────────────────────────────────────────
df = df[df["Price_USD"] > 0]
df = df[df["Units_Sold"] > 0]
df = df[df["Revenue_USD"] > 0]

# ── 6. Recalculate Revenue to ensure consistency ──────────────────────────────
df["Revenue_USD"] = (df["Price_USD"] * df["Units_Sold"]).round(2)

# ── 7. Derived columns for Power BI ──────────────────────────────────────────
df["Year"]       = df["Date"].dt.year
df["Month"]      = df["Date"].dt.month
df["Month_Name"] = df["Date"].dt.strftime("%B")
df["Quarter"]    = "Q" + df["Date"].dt.quarter.astype(str)
df["Day_Name"]   = df["Date"].dt.strftime("%A")

# Price tier segmentation
def price_tier(price):
    if price < 80:
        return "Budget"
    elif price < 160:
        return "Mid-Range"
    else:
        return "Premium"

df["Price_Tier"] = df["Price_USD"].apply(price_tier)

# Region mapping
region_map = {
    "USA": "North America",
    "UK": "Europe",
    "France": "Europe",
    "Germany": "Europe",
    "UAE": "Middle East",
    "Saudi Arabia": "Middle East",
    "India": "Asia",
}
df["Region"] = df["Country"].map(region_map).fillna("Other")

# ── 8. Sort & reset index ─────────────────────────────────────────────────────
df.sort_values(["Date", "Sale_ID"], inplace=True)
df.reset_index(drop=True, inplace=True)

# ── 9. Export ─────────────────────────────────────────────────────────────────
df.to_csv(OUT_PATH, index=False)
print(f"\nCleaned file saved to: {OUT_PATH}")
print(f"Final shape: {df.shape}")
print(f"\nColumns: {df.columns.tolist()}")
print(f"\nSample:\n{df.head(3).to_string()}")
