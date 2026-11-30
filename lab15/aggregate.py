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

by_region = (df.groupby('region')['revenue'].sum().reset_index()
             .sort_values('revenue', ascending=False))

print(by_region.sort_values("aov", ascending=False))

print("---Exercise 6---")

by_region = df.groupby('region').agg({"revenue": "sum", "order_id": "count"}).reset_index()

by_region["aov"] = by_region["revenue"] / by_region["order_id"]

print(by_region.sort_values("aov", ascending=False))

print(by_region)


plt.figure(figsize=(10,5))

plt.bar(df['region'], df['revenue'],
        color="#187EE3")

plt.title('Total Revenue by Region')

plt.ylabel('Revenue ($)')

plt.tight_layout()
plt.savefig("charts/q1_revenue_by_region.png", dpi=150)
plt.show()

print("---Exercise 7---")