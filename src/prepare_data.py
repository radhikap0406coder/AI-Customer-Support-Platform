
import pandas as pd

# 1. Load original dataset
df = pd.read_csv("data/customer_support.csv")

# 2. Keep only English tickets
df = df[df["language"] == "en"].copy()

print("English tickets:", len(df))

# 3. Handle missing subject values
df["subject"] = df["subject"].fillna("")

# 4. Combine subject and body
df["text"] = df["subject"] + " " + df["body"].fillna("")

# 5. Remove rows with empty text
df["text"] = df["text"].str.strip()
df = df[df["text"] != ""].copy()

# 6. Keep only useful columns
df = df[["text", "queue", "priority"]]

# 7. Check missing values
print("\nMissing values:")
print(df.isnull().sum())

# 8. Check department distribution
print("\nDepartment distribution:")
print(df["queue"].value_counts())

# 9. Check duplicate records
print("\nDuplicate text records:", df["text"].duplicated().sum())

# 10. Save prepared dataset
df.to_csv("data/english_tickets_processed.csv", index=False)

print("\nPrepared dataset saved successfully!")
print("Final dataset shape:", df.shape)
