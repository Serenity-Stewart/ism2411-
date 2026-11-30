print("---Exercise 1---")

import pandas as pd
import os

df = pd.read_csv('lab15/clean_sales.csv')

df.groupby("region")["revenue"].sum().reset_index()


print("---Exercise 2---")

df = pd.read_csv('lab15/clean_sales.csv', parse_dates=["order_date"])

df.groupby("region")["revenue"].sum().reset_index()

df['month'] = df['order_date'].dt.month

print("---Exercise 3---")

df['profit'] = df['revenue'] - df['cost']
df['margin'] = df['profit'] - df['revenue']
df['month'] = df['order_date'] - dt.month

print("---Exercise 4---")
print("---Exercise 5---")
print("---Exercise 6---")

by_region = df.groupby('region').agg({"revenue": "sum", "order_id": "count"}).reset_index()

by_region["aov"] = by_region["revenue"] / by_region["order_id"]

print(by_region.sort_values("aov", ascending=False))

print("---Exercise 7---")