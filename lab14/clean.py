# 1.) I would say filling because you have to guess values. However, something important to know is why data is missing or 
# why there's duplicated data.
# 2.) No. This is because they van only see what my data does rather than why. However, I think with enough focus they could figure it out. 
# 3.) I hadn't expected to see the "-3268.00" in the revenue rection since every other amount is positive in comparision.
#

print("---Exercise 1---")

import pandas as pd

import os

df = pd.read_csv('lab14/messy_sales.csv')

print("---DATA INFO---")
df.info()

print("\n---MISSING VALUES---")
print(df.isnull().sum())

print("\n---MISSING PERCENTAGES---")
print((df.isnull().sum() / len(df) * 100).round(2))

print("---Exercise 2---")

df.columns = df.columns.str.lower().str.replace(' ','_')
print(df.columns.tolist())

print("---Exercise 3---")

print("Shape before:", df.shape)

df = df.dropna(subset=['order_id', 'order_date'])

df['unit_price'] = pd.to_numeric(df['unit_price'].astype(str).str.replace('$', '', regex=False).str.replace(',', '', regex=False), errors='coerce')
df['quantity_sold'] = pd.to_numeric(df['quantity_sold'], errors='coerce')

df['unit_price'] = df['unit_price'].fillna(df['unit_price'].mean())
df['quantity_sold'] = df['quantity_sold'].fillna(df['quantity_sold'].mean())

print("Shape after:", df.shape)
print(df.isnull().sum())

print("---Exercise 4---")

import pandas as pd

df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
print("NaT count:", df["order_date"].isna().sum())


df["unit_price"] = (
    df["unit_price"]
    .astype(str)
    .str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False)
    .astype(float)
)

df["quantity_sold"] = df["quantity_sold"].astype(int)
df["revenue"] = (df["unit_price"] * df["quantity_sold"]).round(2)

print(df.dtypes)

print("---Exercise 5---")

print("Duplicate rows:", df.duplicated().sum())

df = df.drop_duplicates()

print("New shape:", df.shape)

print("---Exercise 6---")

print(df.describe())

df = df[df['quantity_sold'] != 9999]

print("\nAfter dropping placeholder quantity_sold = 9999:")
print(df.describe())

print("---Exercise 7---")

os.makedirs("data", exist_ok=True)
df.to_csv("data/clean_sales.csv", index=False)

df_reloaded = pd.read_csv("data/clean_sales.csv")
df_reloaded.info()

df_reloaded = pd.read_csv("data/clean_sales.csv", parse_dates=["order_date"])
df_reloaded.info()