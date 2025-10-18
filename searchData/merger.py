import pandas as pd

df1 = pd.read_csv("output_ALL.csv")
df2 = pd.read_csv("output_ALL_depId.csv")

# Filter rows from df1 whose 'id' are not in df2
new_rows = df1[~df1['id'].isin(df2['id'])]

# Keep only columns that exist in df2 to ensure same columns
new_rows = new_rows[df2.columns.intersection(new_rows.columns)]

# Append new rows to df2
merged_df = pd.concat([df2, new_rows], ignore_index=True)

# Optional: remove any exact duplicate rows if necessary
merged_df = merged_df.drop_duplicates()

# Save the merged dataset
merged_df.to_csv("merged_output.csv", index=False)

