import pandas as pd

df = pd.read_csv("Capstone_project/data/capstone_it_helpdesk.csv")   # your dataset's file name
print(df.shape)
print(df.head())
df.info()
print(df.isnull().sum())
print(df.describe())

# Observation: 
#1.) Shape: (5000,9) or 5000 rows and 9 columns
#2.) Dirty Columns: Missing values under Satisfaction (702), Channel (120), Opened Date (27)
#Wrong Data Types: Some Billed amount data stored as str instead of float64. Some opened data is stored as str instead of datetime.
# Outliers: Resolution hours max of 9999.0 while the 75th percent is only 12.6. Resolution Hours has a min of 0.0.
#3.) Category: Password Reset, software, network, hardware, email, access request, printer, security
#Priority: Low, medium, high, critical
# Channel: Phone, chat, email, portal
# Client size: Small, medium, enterprise