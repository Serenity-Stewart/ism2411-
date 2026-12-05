"""
ISM2411 Capstone - IT_Helpdesk_Analysis
Author: Serenity Stewart
Date:   12/04/2026

Business Questions:
    1.) Which ticket types take longest, and which miss their deadline most? 
Takes the longest: Hardware, Security, and Network (takes up to 20 - 60+ hours). However, Security takes the longest overall.
Missed most deadlines: Security, Hardware, and Network. Security however also misses the deadline the most.

    2.) Which support channel has the happiest clients? 
Chat as it has the highest customer satisfaction score of 4.51.

    3.) Which day of the week is busiest, and did anything unusual happen in the fall?
Monday and Tuesday had the most tickets - making it the busiest. Then in the fall between late September through October there was a spike of incidents.

    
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
CHARTS_DIR = Path("charts")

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

#-- 2. CLEAN ----------------------------------
#standardize column names
df.columns = (
    df.columns.str.strip()
    .str.lower()
    .str.replace(" ", "_", regex=False)
)

#remove duplicates

df = df.drop_duplicates()
print("Clean shape:", df.shape)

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

# --- 3. DERIVED COLUMNS -------------------------

df["revenue"] = df["billed_amount"]
df["quarter"] = df["opened_date"].dt.quarter
df["month"] = df["opened_date"].dt.to_period("M")
df["day_of_week"] = df["opened_date"].dt.day_name()

# --4. DESCRIPTIVE SUMMARY -------------------
print("\n--- CLEANED DATA SUMMARY ---")
print(df.info())
print("\nCategory Value Counts:")
print(df["category"].value_counts())
print("\nNumeric Summary:")
print(df[["resolution_hours", "billed_amount", "satisfaction"]].describe())

#can't find line putting graphs in wrong folder - put this code to stop it
CHARTS_DIR = Path(__file__).resolve().parent / "charts"
CHARTS_DIR.mkdir(exist_ok=True)
#-- 5. BUSINESS QUESTION 1----------------------
# Question 1: Which ticket type takes longest, and which misses their deadline the most 

q1_summary = (
    df.groupby("category")
    .agg(
        ticket_count=("ticket_id", "count"),
        avg_resolution_hrs=("resolution_hours", "mean"),
        sla_miss_rate=("is_sla_credit", lambda s: s.mean() * 100),
    )
    .sort_values("avg_resolution_hrs", ascending=False)
)
print("=== Q1: CLIENT SATISFACTION BY SUPPORT CHANNEL ===")
print(q1_summary.round(2), "\n")

fig, ax1 = plt.subplots(figsize=(9.5, 5))
x = np.arange(len(q1_summary))
ax1.bar(x - 0.18, q1_summary["avg_resolution_hrs"], width=0.36, color="#051c9f", label="Avg resolution Hours")
ax1.set_ylabel("Average Resolution Hours", color="#059f4f", fontweight="bold")
ax1.set_xticks(x)
ax1.set_xticklabels(q1_summary.index, rotation=15)
ax1.set_ylim(0, q1_summary["avg_resolution_hrs"].max() * 1.25)

ax2 = ax1.twinx()
ax2.spines["top"].set_visible(False)
ax2.bar(x + 0.18, q1_summary["sla_miss_rate"], width=0.36, color="#9f0580", label="SLA Miss rate (%)")
ax2.set_ylabel("Tickets Missing Deadline (%)", color="#839f05", fontweight="bold")
ax2.yaxis.set_major_formatter(mtick.PercentFormatter())
ax2.set_ylim(0, max(35, q1_summary["sla_miss_rate"].max() * 1.3))

plt.title("Q1: Resolution Time & SLA Deadline Miss Rate by Ticket Type (2025)", fontsize=12, fontweight="bold", pad=12)
fig.legend(loc="upper right", bbox_to_anchor=(0.88, 0.88), frameon=False)
plt.tight_layout()
plt.savefig(CHARTS_DIR / "q1_duration_and_sla_by_category.png")
plt.close()

#--- 6. BUSINESS QUESTION 2----------------
# Question 2: Which support channel has the happiest clients?

channel_df = df[df["channel"] != "Unknown"].copy()
q2_summary = (
    channel_df.groupby("channel")
    .agg(
        tickets=("ticket_id", "count"),
        avg_satisfaction=("satisfaction", "mean"),
        avg_resolution_hrs=("resolution_hours", "mean"),
    )
    .sort_values("avg_satisfaction", ascending=False)
)
print("=== Q2: CLIENT SATISFACTION BY SUPPORT CHANNEL ===")
print(q2_summary.round(2), "\n")

fig, ax = plt.subplots(figsize=(8, 5))
colors = ["#059f67", "#9f056e", "#051c9f", "#9f7905"]
bars = ax.bar(q2_summary.index, q2_summary["avg_satisfaction"])
ax.set_ylim(0, 5.5)
ax.set_xlabel("Support Channel")
ax.set_ylabel("Average Satisfaction Score (1-5 Scale)")
ax.set_title("Q2: Average Client Satisfaction by Support Channel (2025)", fontsize=12, fontweight="bold", pad=12)

for bar in bars:
    height = bar.get_height()
    ax.text(bar.get_x() + bar.get_width() / 2, height + 0.1, f"{height:.2f}", ha="center", fontweight="bold")

plt.tight_layout()
plt.savefig(CHARTS_DIR / "q2_satisfaction_by_channel.png")
plt.close()

#-- 7. BUSINESS QUESTION 3--------------------
# Question 3: Which day of the week is the busiest, and did anything unusual happen in the fall?

day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
q3_day = (
    df.groupby("day_of_week")
    .agg(
        ticket_volume=("ticket_id", "count"),
        avg_resolution_hrs=("resolution_hours", "mean"),
    )
    .reindex(day_order)
)
print("=== Q3A: TICKET VOLUME BY DAY OF WEEK ===")
print(q3_day.round(2), "\n")

q3_month = (
    df.groupby("month")
    .agg(
        ticket_volume=("ticket_id", "count"),
        net_revenue=("billed_amount", "sum"),
        avg_resolution_hrs=("resolution_hours", "mean"),
        avg_satisfaction=("satisfaction", "mean"),
    )
    .sort_index()
)
q3_month.index = q3_month.index.astype(str)
print("=== Q3: MONTHLY TICKET VOLUME & FALL ANOMALY CHECK (2025) ===")
print(q3_month.round(2), "\n")

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))

day_colors = ["#8e39a8" if d not in ["Saturday", "Sunday"] else "#9bb1d4" for d in q3_day.index]
ax1.bar(q3_day.index, q3_day["ticket_volume"], color=day_colors)
ax1.set_title("Ticket Volume by Day of Week", fontsize=12, fontweight="bold")
ax1.set_xlabel("Day of Week")
ax1.set_ylabel("Total Tickets")
ax1.tick_params(axis="x", rotation=35)

ax2.plot(q3_month.index, q3_month["avg_resolution_hrs"], marker="o", linewidth=2.5, color="#7526b1", label="Avg Resolution Hrs")
ax2.set_title("Fall Surge: Resolution Hours Spiked in Sept-Oct 2025", fontsize=12, fontweight="bold")
ax2.set_xlabel("Month (2025)")
ax2.set_ylabel("Average Resolution Hours", color="#7526b1", fontweight="bold")
ax2.tick_params(axis="x", rotation=45)

plt.suptitle("Q3: Weekly Ticket Volume & Fall 2025 Operational Surge", fontsize=13, fontweight="bold", y=1.02)
plt.tight_layout()
plt.savefig(CHARTS_DIR / "q3_day_of_week_and_fall_anomaly.png",bbox_inches="tight")
plt.close()


# -- 8. SAVE CLEAN DATA --------------------
df.to_csv(DATA_DIR / "clean_data.csv", index=False)
print("\nCapstone complete. Clean data saved to data/clean_data.csv")