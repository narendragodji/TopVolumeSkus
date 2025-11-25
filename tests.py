import pandas as pd
from data_retriever import DataRetriever
import os
import glob

# ------------------------------------------
# FUNCTION TO AUTO-LOAD FILE
# ------------------------------------------
def load_data_from_folder():
    """Load CSV or Excel file from the current folder."""
    folder_path = os.getcwd()

    # Look for CSV files
    csv_files = glob.glob(os.path.join(folder_path, "*.csv"))

    # Look for Excel files
    excel_files = glob.glob(os.path.join(folder_path, "*.xlsx")) + \
                  glob.glob(os.path.join(folder_path, "*.xls"))

    if csv_files:
        file_path = csv_files[0]
        print(f"📄 Loaded CSV file: {os.path.basename(file_path)}")
        return pd.read_csv(file_path), os.path.basename(file_path)

    elif excel_files:
        file_path = excel_files[0]
        print(f"📄 Loaded Excel file: {os.path.basename(file_path)}")
        return pd.read_excel(file_path), os.path.basename(file_path)

    else:
        print("❌ No CSV or Excel file found in folder.")
        return None, None


# ------------------------------------------
# LOAD YOUR DATA AUTOMATICALLY
# ------------------------------------------
df, filename = load_data_from_folder()

if df is None:
    print("❌ Unable to continue — no data file found.")
    exit()

retriever = DataRetriever(df)

# ------------------------------------------
# LIST OF ALL 50+ QUESTIONS
# ------------------------------------------

questions = [

    # 1. ASP / Pricing-Related Queries
    "What is the average ASP of HP devices across all form factors?",
    "Which OEM has the highest ASP in August 2026?",
    "For Lenovo devices, what’s the average discount % and discount $ in September 2026?",
    "What’s the average OPP (on-promotion price) vs MSRP for Hero SKUs?",
    "Which price band (PB by ASP) contributes the most volume overall?",
    "For 16-inch convertibles, how does the ASP compare between July and September 2026?",
    "What is the ASP trend across the weeks of August for the Yoga 7 16?",

    # 2. Volume & Share Queries
    "Which 15-inch PC sold the most units, at what ASP, and how does it compare to volume at MSRP?",
    "What is the total volume sold by Dell in Q3 FY26?",
    "Which subfamily contributed the highest volume share (%) for HP?",
    "How much volume was gained or lost between Week 1 and Week 4 of August for the Victus 15?",
    "Compare Hero vs Non-Hero volume contribution % for July 2026.",
    "Which OEM had the largest weekly volume spike in September 2026?",
    "Show top 5 SKUs by total volume and their corresponding average ASP.",

    # 3. Discount & Elasticity Queries
    "Which SKUs show the biggest discount % in September 2026?",
    "How does volume change when discount % increases beyond 30%?",
    "For HP Omnibook devices, what’s the average ASP and volume when discount $ is greater than $300?",
    "Compare Hero and Non-Hero SKUs in terms of discount impact on ASP.",
    "At which price band is the discount elasticity (change in volume vs change in ASP) the highest?",

    # 4. Device Specification-Based Queries
    "Among convertibles (Form Factor = CONV), which processor family sells most units?",
    "What’s the average ASP for Raptor Lake vs Meteor Lake devices?",
    "Which screen size segment (14”, 15”, 16”) generates the highest ASP-to-volume ratio?",
    "How many 16GB RAM, 512GB SSD devices are sold in total, and what is their average discount?",
    "Which subfamily has the best ASP among Lunar Lake processors?",
    "What’s the MSRP difference between convertible and traditional notebooks?",

    # 5. Time Series / Trend Queries
    "Show weekly ASP trend for HP in August 2026.",
    "How does volume trend differ between Hero and Non-Hero SKUs over July–September 2026?",
    "Which OEM saw a steady ASP decline across all weeks?",
    "For the Victus 15, what’s the week-over-week ASP change from July W1 to September W4?",
    "Identify weeks where ASP dropped but volume increased, suggesting price sensitivity.",

    # 6. Comparative Insights
    "Compare Yoga 7 16 and OmniBook X 16 in terms of ASP, volume, and discount %.",
    "Between HP and Lenovo, who had better ASP stability across weeks in August 2026?",
    "What’s the volume contribution % difference between Hero and Non-Hero SKUs for the same OEM?",
    "Which form factor gives the best ASP vs volume trade-off?",
    "How do convertibles under $800 MSRP perform vs traditional notebooks above $1000 MSRP?"
]

# ------------------------------------------
# RUN BULK TESTS
# ------------------------------------------
print("\n\n========== RUNNING BULK TESTS ==========\n")

for i, q in enumerate(questions, 1):
    print("\n" + "="*140)
    print(f"TEST #{i}: {q}")
    print("-"*140)

    try:
        sql = retriever.convert_to_sql(q)
        print("\nGenerated SQL:\n", sql)

        result = retriever.run_sql(sql)
        print("\nOutput (first 5 rows):")
        print(result.head())

    except Exception as e:
        print("\n❌ ERROR:")
        print(str(e))

print("\n\n========== DONE ==========\n")
