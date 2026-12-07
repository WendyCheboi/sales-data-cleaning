
import pandas as pd
from pathlib import Path

# Create project paths
BASE_DIR = Path(__file__).parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

RAW_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# Simulated sales export — create it only if it doesn't exist
raw_file = RAW_DIR / "sales_raw.csv"

if not raw_file.exists():
    sample_data = {
        "Order_ID": ["ORD001", "ORD002", "ORD003", "ORD004",
                     "ORD005", "ORD005", "ORD007", "ORD008"],
        "Order_Date": ["2026-09-01", "2026-09-02", "2026-09-02",
                       "2026-09-03", "2026-09-04", "2026-09-04",
                       "2026-09-05", "2026-09-06"],
        "Product": ["Laptop", "Mouse", "Keyboard", "Monitor",
                    "Mouse", "Mouse", "Laptop", "Keyboard"],
        "Quantity": [1, 2, 1, 1, 3, 3, None, 2],
        "Unit_Price": [75000, 1500, 2500, 18000, 1500, 1500, 75000, None],
        "Region": ["Nairobi", "Mombasa", "Nairobi", "Kisumu",
                   "Mombasa", "Mombasa", "Nairobi", None],
        "Payment_Status": ["Paid", "Paid", "Paid", "Pending",
                           "Paid", "Paid", "Paid", "paid"]
    }

    pd.DataFrame(sample_data).to_csv(raw_file, index=False)

# Load the original data
df = pd.read_csv(raw_file)

print("Original data:")
print(df.to_string(index=False))


print("\n--- DATASET OVERVIEW ---")
print("Rows and columns:", df.shape)

print("\n--- COLUMN TYPES AND NON-MISSING VALUES ---")
df.info()

print("\n--- MISSING VALUES ---")
print(df.isnull().sum())

print("\n--- DUPLICATE ROWS ---")
print(df.duplicated().sum())

print("\n--- UNIQUE ORDER IDs ---")
print(df["Order_ID"].nunique())

print("\n--- PAYMENT STATUS VALUES ---")
print(df["Payment_Status"].value_counts(dropna=False))


print("\n--- INVESTIGATING DUPLICATES ---")
print(df[df.duplicated(keep=False)].to_string(index=False))

print("\n--- RECORDS WITH MISSING VALUES ---")
print(df[df.isnull().any(axis=1)].to_string(index=False))

print("\n--- CHECKING ORDER IDs ---")
print(df[df["Order_ID"].duplicated(keep=False)].to_string(index=False))


# Create a working copy so the original data stays unchanged
clean_df = df.copy()

print("\nOriginal rows:", len(df))
print("Working-copy rows:", len(clean_df))

# Remove exact duplicate rows from the working copy
clean_df = clean_df.drop_duplicates()

print("\nRows after removing duplicates:", len(clean_df))
print("Remaining duplicate rows:", clean_df.duplicated().sum())


# Standardize capitalization and remove extra spaces
clean_df["Payment_Status"] = (
    clean_df["Payment_Status"].str.strip().str.title()
)

print("\nPayment status after standardization:")
print(clean_df["Payment_Status"].value_counts(dropna=False))


print("\n--- INVESTIGATING MISSING VALUES ---")

# Look at existing laptop orders
print("\nLaptop records:")
print(clean_df[clean_df["Product"] == "Laptop"].to_string(index=False))

# Look at existing keyboard orders
print("\nKeyboard records:")
print(clean_df[clean_df["Product"] == "Keyboard"].to_string(index=False))

# Compare prices for each product
print("\nProduct price summary:")
print(clean_df.groupby("Product")["Unit_Price"].agg(
    ["count", "min", "max", "median"]
))


# Fill missing keyboard price using the observed product median
keyboard_price = clean_df.loc[
    clean_df["Product"] == "Keyboard", "Unit_Price"
].median()

clean_df.loc[
    (clean_df["Product"] == "Keyboard") &
    (clean_df["Unit_Price"].isna()),
    "Unit_Price"
] = keyboard_price

# Keep quantity and region missing until verified
print("\n--- MISSING VALUES AFTER CLEANING ---")
print(clean_df.isnull().sum())

print("\n--- UPDATED DATA ---")
print(clean_df.to_string(index=False))


# Convert Order_Date to datetime
clean_df["Order_Date"] = pd.to_datetime(
    clean_df["Order_Date"],
    errors="coerce"
)

clean_df["Quantity"] = clean_df["Quantity"].astype("Int64")

print("\n--- UPDATED DATA TYPES ---")
print(clean_df.dtypes)


# Save cleaned data in the processed folder
output_file = PROCESSED_DIR / "sales_cleaned.csv"

clean_df.to_csv(output_file, index=False)

print("\n--- FILE SAVED ---")
print("Saved to:", output_file)


# Read the saved cleaned file
verified_df = pd.read_csv(output_file)

print("\n--- FINAL VERIFICATION ---")
print("Rows:", verified_df.shape[0])
print("Columns:", verified_df.shape[1])
print("Duplicate rows:", verified_df.duplicated().sum())
print("Missing values:")
print(verified_df.isnull().sum())

print("\nSaved file preview:")
print(verified_df.head())


print("\n--- DATA VALIDATION ---")

# Check for negative quantities
print("\nNegative quantities:")
print(clean_df[clean_df["Quantity"] < 0])

# Check for zero or negative prices
print("\nInvalid prices:")
print(clean_df[clean_df["Unit_Price"] <= 0])

# Check valid payment statuses
valid_statuses = ["Paid", "Pending"]

print("\nUnexpected payment statuses:")
print(
    clean_df[
        ~clean_df["Payment_Status"].isin(valid_statuses)
    ]
)

# Check dates in the future
print("\nFuture order dates:")
print(
    clean_df[
        clean_df["Order_Date"] > pd.Timestamp.today().normalize()
    ]
)


print("\n--- ADDITIONAL DATA VALIDATION ---")

# Check missing values
print("\nRecords with missing values:")
print(clean_df[clean_df.isnull().any(axis=1)])

# Check unexpected products
valid_products = ["Laptop", "Mouse", "Keyboard", "Monitor"]

print("\nUnexpected products:")
print(
    clean_df[
        ~clean_df["Product"].isin(valid_products)
    ]
)

# Check quantities that are zero
print("\nZero quantities:")
print(clean_df[clean_df["Quantity"] == 0])

# Check dates that could not be converted
print("\nInvalid dates:")
print(clean_df[clean_df["Order_Date"].isna()])

print("\n--- ADDITIONAL DATA VALIDATION ---")

# Check records with missing values
print("\nRecords with missing values:")
print(clean_df[clean_df.isnull().any(axis=1)])

# Check unexpected products
valid_products = ["Laptop", "Mouse", "Keyboard", "Monitor"]

print("\nUnexpected products:")
print(clean_df[~clean_df["Product"].isin(valid_products)])

# Check zero quantities
print("\nZero quantities:")
print(clean_df[clean_df["Quantity"] == 0])

# Check invalid dates
print("\nInvalid dates:")
print(clean_df[clean_df["Order_Date"].isna()])

print("\n--- SALES ANALYSIS ---")

# Calculate revenue for each order
clean_df["Revenue"] = clean_df["Quantity"] * clean_df["Unit_Price"]

print("\nRevenue per order:")
print(clean_df[["Order_ID", "Product", "Quantity", "Unit_Price", "Revenue"]])

# Calculate total revenue
total_revenue = clean_df["Revenue"].sum()

print("\nTotal Revenue:")
print(total_revenue)

# Calculate revenue by product
product_revenue = clean_df.groupby("Product")["Revenue"].sum()

print("\nRevenue by Product:")
print(product_revenue)

# Calculate total units sold by product
units_sold = clean_df.groupby("Product")["Quantity"].sum()

print("\nUnits Sold by Product:")
print(units_sold)

# Calculate revenue by region
region_revenue = clean_df.groupby("Region")["Revenue"].sum()

print("\nRevenue by Region:")
print(region_revenue)

# Create a product performance summary
product_summary = clean_df.groupby("Product").agg(
    Total_Revenue=("Revenue", "sum"),
    Units_Sold=("Quantity", "sum"),
    Number_of_Orders=("Order_ID", "count")
)

print("\nProduct Performance Summary:")
print(product_summary)

# Sort products by total revenue
product_summary = product_summary.sort_values(
    by="Total_Revenue",
    ascending=False
)

print("\nProduct Performance (Highest Revenue First):")
print(product_summary)