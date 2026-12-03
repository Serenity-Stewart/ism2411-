import os
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
CHARTS_DIR = BASE_DIR / "charts"

DATA_DIR.mkdir(exist_ok=True)
CHARTS_DIR.mkdir(exist_ok=True)

os.makedirs("data", exist_ok=True)
os.makedirs("charts", exist_ok=True)


plt.rcParams["figure.dpi"] = 150
plt.rcParams["axes.spines.top"] = False
plt.rcParams["axes.spines.right"] = False

raw_path = "Capstone_project/it_helpdesk_capstone/data/capstone_it_helpdesk.csv"
clean_path = "Capstone_project/it_helpdesk_capstone/data/clean_data.csv"

df = pd.read_csv(raw_path)
print(f"Initial dataset shape: {df.shape[0]} rows, {df.shape[1]} columns")

df.columns = (
    df.columns.str.strip()
    .str.lower()
    .str.replace(" ", "_", regex=False)
)

duplicates_removed = df.duplicated().sum()
df = df.drop_duplicates().copy()
print(f"Removed {duplicates_removed} exact duplicate rows.")

df["billed_amount"] = (
    df["billed_amount"]
    .astype(str)
    .str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False)
    .str.strip()
)
df["billed_amount"] = pd.to_numeric(df["billed_amount"], errors="coerce")

df["is_sla_credit"] = df["billed_amount"] < 0
print(f"Flagged {df['is_sla_credit'].sum()} negative billed_amount rows as SLA credits.")

df["opened_date"] = pd.to_datetime(
    df["opened_date"].astype(str).str.strip(),
    format="mixed",
    errors="coerce"
)

invalid_dates_removed = df["opened_date"].isna().sum()
df = df.dropna(subset=["opened_date"]).copy()
print(f"Dropped {invalid_dates_removed} rows with missing or impossible dates.")

df["category"] = df["category"].astype(str).str.strip().str.title()

typo_corrections = {
    "Network": "Network",
    "Hard Ware": "Hardware",
}
df["category"] = df["category"].replace(typo_corrections)

for col in ["priority", "channel", "client_size"]:
    df[col] = df[col].replace(r"^\s*$", np.nan, regex=True)
    df[col] = df[col].where(df[col].isna(), df[col].astype(str).str.strip().str.title())

impossible_hours = (df["resolution_hours"] >= 9999).sum()
df.loc[df["resolution_hours"] >= 9999, "resolution_hours"] = np.nan
print(f"Replaced {impossible_hours} impossible resolution_hours (9999) with NaN")

df["is_zero_hour"] = df["resolution_hours"] == 0
print(f"Flagged {df['is_zero_hour'].sum()} zero-hour resolution tickets.")

missing_channel = df["channel"].isna().sum()
df["channel"] = df["channel"].fillna("Unknown")
print(f"Imputed {missing_channel} missing 'channel' values with 'unknown'.")
print(f"Left {df['satisfaction'].isna().sum()} missing 'satisfaction' values as NaN")

print("\n--- CLEANED DATA SUMMARY ---")
print(df.info())
print("\nCategory Value Counts:")
print(df["category"].value_counts())
print("\nNumeric Summary:")
print(df[["resolution_hours", "billed_amount", "satisfaction"]].describe())

df.to_csv(clean_path, index=False)
print(f"\nExported {len(df)} clean rows to {clean_path}")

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

fig, ax = plt.suplots(figsize=(9, 5))
y_pos = np.arange(len(q1_summary))
ax.barh(y_pos - 0.18, q1_summary["gross_revenue"], height=0.36, label="Gross Billed Revenue", color="#059f67")
ax.barh(y_pos + 0.18, q1_summary["net_revenue"], height=0.36, label="Net Revenue (After SLA Credits)", color="#059f67")
ax.set_yticks(y_pos)
ax.set_yticklabels(q1_summary.index)
ax.xaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
ax.set_title("Q1: Gross vs. Net Billed Revenue by Ticket Category (2025)", fontdize=12, fontweight="bold", pad=12)
ax.set_xlabel("Amount (USD)")
ax.legend(frameon=False, loc="lower right")
plt.tight_layout()
plt.savefig(CHARTS_DIR / "q1_revenue_by_category.png")
plt.close()

