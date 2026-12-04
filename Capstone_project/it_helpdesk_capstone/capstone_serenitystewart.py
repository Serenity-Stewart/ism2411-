"""
ISM2411 Capstone - IT_Helpdesk_Analysis
Author: Serenity Stewart
Date:   12/04/2026

Business Questions:
    1.) Which ticket types take longest, and which miss their deadline most? 
Takes the longest: Hardware, Security, and Network (takes up to 20 - 60+ hours)
Missed most deadlines: Security, Hardware, and Network ( negative billed amounts from -$75 and -$300)

    2.) Which support channel has the happiest clients? 
Chat (highest customer satisfaction score)

    3.) Which day of the week is busiest, and did anything unusual happen in the fall?
Monday and Tuesday (most tickets)

    
AI Disclosure: AI was used for coding errors and verification on which files my data should correctly
go in (hence things constantly being moved around)."""

#M13 Observation:
# 1.) Column Headers : Having spaces and capital letters ('Opened Date') instead of 'opened_date'
# 2.) Duplicates of rows with the same ticket ID's / values
# 3.) Mixed dates:  
# - being stored as str or object instead of datetime.
# - mixed ways of typing dates (ex. '02/12/2025' & '2025-01-01')
# - blank / missing data in Ticket ID's
# - Placeholders for unknown data (ex. 'unknown' & 'pending')
# - Incorrect / impossible calender dates (ex. '00/00/0000' & '2025-02-30')
# 4.) Money stored as str or object instead of a float 
# 5.) Negative dollars occuring on the high or critical priority data sets.
# 6.) Typos / whitespace : 'Netwrok' or 'Email ', inconsistant capitalization
# 7.) Outliers that aren't possible (ex. 9999 or 0 hours)
# 8.) missing values - (ex. in 'Opened Date' and 'Channel') 


from pathlib import Path
import pandas as pd
import numpy as np
import os
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick

# Setup portable project paths
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
DATA_DIR.mkdir(exist_ok=True)
CHARTS_DIR.mkdir(exist_ok=True)

plt.rcParams["figure.dpi"] = 150
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False

# -- 1. LOAD -----------------------------------

DATA_FILE = DATA_DIR / "capstone_it_helpdesk.csv"
df = pd.read_csv(DATA_FILE)
print("Raw shape:", df.shape)
print(df.head())
df.info()
print(df.isnull().sum())
print(df.describe(include="all"))
print(f"Exact duplicates found: {df.duplicates().sum()}")

#-- 2. CLEAN ----------------------------------
#standardize column names
df.columns = (
    df.columns.str.strip()
    .str.lower()
    .str.replace(" ", "_", regex=False)
)

#remove duplicates
duplicates_removed = df.duplicated().sum()
df = df.drop_duplicates().copy()
print(f"Removed {duplicates_removed} exact duplicate rows.")

#fix billed_amount
df["billed_amount"] = (
    df["billed_amount"]
    .astype(str)
    .str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False)
    .str.strip()
)
df["billed_amount"] = pd.to_numeric(df["billed_amount"], errors="coerce")

#Flag negative amounts as SLA breach credits
df["is_sla_credit"] = df["billed_amount"] < 0
print(f"Flagged {df['is_sla_credit'].sum()} negative billed_amount rows as SLA credits.")

# Parse opened_date - coerce bad dates to NaT
df["opened_date"] = pd.to_datetime(
    df["opened_date"].astype(str).str.strip(),
    format="mixed",
    errors="coerce"
)

# Drop rows missing essential identifiers
invalid_dates_removed = df["opened_date"].isna().sum()
df = df.dropna(subset=["opened_date"]).copy()
print(f"Dropped {invalid_dates_removed} rows with missing or impossible dates.")

# Fix category typos
df["category"] = df["category"].astype(str).str.strip().str.title()

typo_corrections = {
    "Netwrok": "Network",
    "Hard Ware": "Hardware",
}
df["category"] = df["category"].replace(typo_corrections)

for col in ["priority", "channel", "client_size"]:
    df[col] = df[col].replace(r"^\s*$", np.nan, regex=True)
    df[col] = df[col].where(df[col].isna(), df[col].astype(str).str.strip().str.title())

# Remove impossible values 
impossible_hours = (df["resolution_hours"] >= 9999).sum()
df.loc[df["resolution_hours"] >= 9999, "resolution_hours"] = np.nan
print(f"Replaced {impossible_hours} impossible resolution_hours (9999) with NaN")

df["is_zero_hour"] = df["resolution_hours"] == 0
print(f"Flagged {df['is_zero_hour'].sum()} zero-hour resolution tickets.")

# Fill missing channel with "Unknown"
missing_channel = df["channel"].isna().sum()
df["channel"] = df["channel"].fillna("Unknown")
print(f"Imputed {missing_channel} missing 'channel' values with 'unknown'.")
print(f"Left {df['satisfaction'].isna().sum()} missing 'satisfaction' values as NaN")

print("Clean shape:", df.shape)

print("\n--- CLEANED DATA SUMMARY ---")
print(df.info())
print("\nCategory Value Counts:")
print(df["category"].value_counts())
print("\nNumeric Summary:")
print(df[["resolution_hours", "billed_amount", "satisfaction"]].describe())

#-------------------

q1_summary = (
    df.groupby("category")
    .agg(
        ticket_count=("ticket_id", "count"),
        gross_revenue=("billed_amount", lambda s: s[s > 0].sum()),
        sla_credits=("billed_amount", lambda s: s[s < 0].sum()),
        net_revenue=("billed_amount", "sum"),
    )
    .sort_values("net_revenue", ascending=True)
)
print("=== Q1: REVENUE & SLA CREDITS BY CATEGORY ===")
print(q1_summary.sort_values("net_revenue", ascending=False).round(2), "\n")

fig, ax = plt.subplots(figsize=(9, 5))
y_pos = np.arange(len(q1_summary))
ax.barh(y_pos - 0.18, q1_summary["gross_revenue"], height=0.36, label="Gross Billed Revenue", color="#059f67")
ax.barh(y_pos + 0.18, q1_summary["net_revenue"], height=0.36, label="Net Revenue (After SLA Credits)", color="#3960a8")
ax.set_yticks(y_pos)
ax.set_yticklabels(q1_summary.index)
ax.xaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
ax.set_title("Q1: Gross vs. Net Billed Revenue by Ticket Category (2025)", fontsize=12, fontweight="bold", pad=12)
ax.set_xlabel("Amount (USD)")
ax.legend(frameon=False, loc="lower right")
plt.tight_layout()
plt.savefig(CHARTS_DIR / "q1_revenue_by_category.png")
plt.close()

#------------------------

priority_order = ["Low", "Medium", "High", "Critical"]
q2_summary = (
    df.groupby("priority")
    .agg(
        tickets=("ticket_id", "count"),
        avg_resolution_hrs=("resolution_hours", "mean"),
        sla_credit_rate=("is_sla_credit", lambda s: s.mean() * 100),
    )
    .reindex(priority_order)
)
print("=== Q2: RESOLUtiON HOURS & SLA CREDIT RATE BY PRIORITY ===")
print(q2_summary.round(2), "\n")

fig, ax1 = plt.subplots(figsize=(8.5, 5))
x = np.arange(len(q2_summary))
ax1.bar(x - 0.18, q2_summary["avg_resolution_hrs"], width=0.36, color="#2a34ba", label= "Avg Resolution Hours")
ax1.set_ylabel("Average Resolution Hours", color="#513f89", fontweight="bold")
ax1.set_xticks(x)
ax1.set_xticklabels(q2_summary.index)
ax1.set_ylim(0, q2_summary["avg_resolution_hrs"].max() * 1.25)

ax2 = ax1.twinx()
ax2.spines["top"].set_visible(False)
ax2.bar(x + 0.18, q2_summary["sla_credit_rate"], width=0.36, color="#02d983", label="SLA credit Rate (%)")
ax2.set_ylabel("Tickets Issued SLA Credit (%)", color="#02d987", fontweight="bold")
ax2.yaxis.set_major_formatter(mtick.PercentFormatter())
ax2.set_ylim(0, 100)

plt.title("Q2: Average Resolution Time & SLA credit Rate by Priority", fontsize=12, fontweight="bold", pad=12)
fig.legend(loc="upper left", bbox_to_anchor=(0.13, 0.88),frameon=False)
plt.tight_layout()
plt.savefig(CHARTS_DIR / "q2_resolution_and_sla_by_priority.png")
plt.close()

#----------------------

csat_df = df.dropna(subset=["resolution_hours", "satisfaction"]).copy()
bins = [-0.1,2,8,24,500]
labels = ["Fast (0-2 hrs)", "Standard (2-8 hrs)", "Slow (8-24 hrs)", "Delayed (24+ hrs)"]
csat_df["speed_tier"] = pd.cut(csat_df["resolution_hours"], bins=bins, labels=labels)

q3_summary = (
    csat_df.groupby("speed_tier", observed=False)
    .agg(
        rated_tickets=("ticket_id", "count"),
        avg_satisfaction=("satisfaction", "mean"),
    )
)

print("=== Q3: CUSTOMER SATISFACTION BY RESOLUTION SPEED TIER ===")
print(q3_summary.round(2), "\n")

fig, ax = plt.subplots(figsize=(8.5, 5))
colors = ["#2a9d8f", "#2a499d", "#2a329d", "#712a9d"]
bars = ax.bar(q3_summary.index, q3_summary["avg_satisfaction"], color=colors, width=0.55)
ax.set_ylim(0, 5.5)
ax.set_ylabel("Average Satisfaction rating (1-5 Scale)")
ax.set_title("Q3: Customer Satisfaction Drops Sharply After 24 Hours", fontsize=12, fontweight="bold", pad=12)

for bar in bars:
    height = bar.get_height()
    ax.text(bar.get_x() + bar.get_width() / 2, height + 0.1, f"{height:.2f}", ha="center", fontweight="bold")

plt.tight_layout()
plt.savefig(CHARTS_DIR / "q3_satisfaction_by_speed.png")
plt.close()

#--------------------------

df["month"] = df["opened_date"].dt.to_period("M")
q4_summary = (
    df.groupby("month")
    .agg(
        ticket_volume=("ticket_id", "count"),
        net_revenue=("billed_amount", "sum"),
    )
    .sort_index()
)
q4_summary.index = q4_summary.index.astype(str)

print("=== Q4: MONTHLY TICKET VOLUME & NET REVENUE TREND (2025) ===")
print(q4_summary.round(2), "\n")

fig, ax1 = plt.subplots(figsize=(10, 5))
ax1.plot(q4_summary.index, q4_summary["net_revenue"], marker="o", linewidth=2.5, color="#7526b1", label="Net Revenue ($)")
ax1.set_ylabel("Net Billed Revenue (USD)", color="#897e3f", fontweight="bold")
ax1.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
ax1.tick_params(axis="x", rotation=45)

ax2 = ax1.twinx()
ax2.spines["top"].set_visible(False)
ax2.bar(q4_summary.index, q4_summary["ticket_volume"], alpha=0.25, color="#9d458b", label="Ticket Volume")
ax2.set_ylabel("Monthly Ticket Count", color="#74a054", fontweight="bold")


plt.title("Q4: Monthly Ticket Volume vs. Net Billed Revenue (2025)", fontsize=12, fontweight="bold", pad=12)
fig.legend(loc="upper left", bbox_to_anchor=(0.12, 0.88),frameon=False)
plt.tight_layout()
plt.savefig(CHARTS_DIR / "q4_monthly_volume_and_revenue.png")
plt.close()