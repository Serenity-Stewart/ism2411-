print("---Exercise 1---")

import pandas as pd
import os

df = pd.read_csv('lab15/clean_sales.csv')

df.groupby("region")["revenue"].sum().reset_index()


print("---Exercise 2---")
print("---Exercise 3---")
print("---Exercise 4---")
print("---Exercise 5---")
print("---Exercise 6---")
print("---Exercise 7---")