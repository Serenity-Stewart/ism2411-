# 1.) Yes, this is because of the simple labels and helpful numerical orders of highest to lowest, etc.
# 2.) [top category/region] drove [amount] which is [x]% above the average [average].
# [top product] accounted for [amount] units, which is [x]% above the average.
# [month/quart] generated [amount] in revenue which is [x]% above the monthly average.
# 3.) The most unclear part for me was attwmpting to initially set the graphs up. Now that i understand, it will be easier to 
# do and analyze in the capstone project.

print("---Exercise 1---")

# Which sales region generates the highest toal revenue?

import pandas as pd
import os
import matplotlib.pyplot as plt

os.makedirs("charts", exist_ok=True)

df = pd.read_csv('lab15/clean_sales.csv')

region_rev = df.groupby("region")['revenue'].sum().reset_index()

print(df.groupby("region")["revenue"].sum().reset_index())

plt.figure(figsize=(8,5))
plt.bar(region_rev["region"], region_rev["revenue"], color="steelblue")
plt.title('Total Revenue by Region')
plt.xlabel("Region")
plt.ylabel('Total Revenue ($)')
plt.tight_layout()
plt.savefig("charts/q1_revenue_by_region.png", dpi=150)
plt.close()


print("---Exercise 2---")

# How does the total sales revenue fluctuate across different months of the year?

#df = pd.read_csv('lab15/clean_sales.csv', parse_dates=["order_date"])
#df.groupby("region")["revenue"].sum().reset_index()

df['order_date'] = pd.to_datetime(df['order_date'])
df['month'] = df['order_date'].dt.month
monthly_rev = df.groupby('month')['revenue'].sum().reset_index()

plt.figure(figsize=(8,5))
plt.bar(monthly_rev["month"], monthly_rev["revenue"], color="steelblue")
plt.xticks(range(1, 13))
plt.title('Monthly Revenue Trend')
plt.xlabel("Month")
plt.ylabel('Total Revenue ($)')
plt.tight_layout()
plt.savefig("charts/q2_monthly_trend.png", dpi=150)
plt.close()

peak_row = monthly_rev.loc[monthly_rev['revenue'].idxmax()]
peak_month = int(peak_row['month'])
peak_rev = peak_row['revenue']
avg_rev = monthly_rev['revenue'].mean()
pct_above = ((peak_rev - avg_rev) / avg_rev) * 100

print(f"Month {peak_month} is the peak month, with revenue {pct_above:.1f}% above the monthly averge.")

print("---Exercise 3---")

# How are the individual order revenues distributed, and is the typical order size skewed by the extreme outliers?

#df['profit'] = df['revenue'] - df['unit_price']
#df['margin'] = df['profit'] - df['revenue']
#df['month'] = df['order_date'].dt.month

plt.figure(figsize=(8,5))
plt.hist(df['revenue'], bins=20, edgecolor='black')
plt.title('Distribution of Order Revenue')
plt.xlabel("Revenue ($)")
plt.ylabel('Frequency')
plt.tight_layout()
plt.savefig("charts/q3_order_distribution.png", dpi=150)
plt.close()

mean_rev = df['revenue'].mean()
median_rev = df['revenue'].median()
print(f"Mean order size: ${mean_rev:.2f}")
print(f"Median order size: ${median_rev:.2f}")

print("The distribution is right-skewed(mean > median), meaning a few unusually large orders pull the average up, so a business analyst should use the median to represent a typical order.")

print("---Exercise 4---")

# Which product categories drive the highest total sales revenue across the business?

aov_by_region = df.groupby('region')['revenue'].mean().sort_values(ascending=False)

plt.figure(figsize=(8,5))
aov_by_region.plot(kind='bar', color='teal', edgecolor='black')
plt.title('Average Order Value (AOV) by Region')
plt.xlabel("Region")
plt.ylabel('Average Over Value ($)')
plt.tight_layout()
plt.savefig("charts/q4_ocustom.png", dpi=150)
plt.close()

print("---Exercise 5---")

# How does total revenue compare across each sales region?

#by_region = (df.groupby('region')['revenue'].sum().reset_index()
#             .sort_values('revenue', ascending=False))

import seaborn as sns
import matplotlib.pyplot as plt

plt.figure(figsize=(8,5))
sns.histplot(data=df, x='revenue', bins=20, kde=True)
plt.title('Distribution of Order Revenue (seaborn)')
plt.xlabel("Revenue ($)")
plt.ylabel('Frequency')
plt.tight_layout()
plt.savefig("charts/q5_seaborn.png", dpi=150)
plt.close()

#by_region = (df)

print("---Exercise 6---")

# which region generates the highest order volume and the highest average order value?

by_region = df.groupby('region').agg({"revenue": "sum", "order_id": "count"}).reset_index()

by_region["aov"] = by_region["revenue"] / by_region["order_id"]

print(by_region.sort_values("aov", ascending=False))

print(by_region)

###

plt.figure(figsize=(10,5))

plt.bar(df['region'], df['revenue'],
        color="#187EE3")

plt.title('Total Revenue by Region')

plt.ylabel('Revenue ($)')

plt.tight_layout()
plt.savefig("charts/q1_revenue_by_region.png", dpi=150)
plt.show()

monthly = df.groupby('month')['revenue'].sum().reset_index()
plt.plot(monthly['month'], monthly['revenue'], marker='o', linewidth=2, color='#60a5fa')

###North has the highest. 

#seaborn - 

print("---Exercise 7---")