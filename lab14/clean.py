

print("---Exercise 1---")

import pandas as pd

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
print("---Exercise 4---")
print("---Exercise 5---")
print("---Exercise 6---")
print("---Exercise 7---")