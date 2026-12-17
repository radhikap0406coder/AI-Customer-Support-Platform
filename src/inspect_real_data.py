
import pandas as pd

# 1. Load real dataset
df = pd.read_csv("data/customer_support.csv")

print("ORIGINAL DATASET")
print("Shape:", df.shape)

# 2. Check columns
print("\nCOLUMNS:")
print(df.columns.tolist())

# 3. Check first 5 records
print("\nFIRST 5 RECORDS:")
print(df.head())

# 4. Check missing values
print("\nMISSING VALUES:")
print(df.isnull().sum())

# 5. Keep only English tickets
df = df[df["language"] == "en"].copy()

print("\nENGLISH DATASET")
print("Shape:", df.shape)

# 6. Check department distribution
print("\nTICKET DEPARTMENT DISTRIBUTION:")
print(df["queue"].value_counts())

# 7. Check priority distribution
print("\nPRIORITY DISTRIBUTION:")
print(df["priority"].value_counts())

# 8. Check ticket types
print("\nTICKET TYPES:")
print(df["type"].value_counts())

# 9. Check sample customer messages
print("\nSAMPLE CUSTOMER MESSAGES:")

for i, row in df.head(3).iterrows():
    print("\nDepartment:", row["queue"])
    print("Priority:", row["priority"])
    print("Subject:", row["subject"])
    print("Body:", row["body"][:300])
