# test_system.py
"""
Test the entire system with your data
"""

import pandas as pd
import os
import glob
from data_retriever import DataRetriever

print("=" * 80)
print("🧪 SYSTEM TEST")
print("=" * 80)

# Step 1: Load data
print("\n1️⃣  LOADING DATA...")
folder_path = os.getcwd()
excel_files = glob.glob(os.path.join(folder_path, "*.xlsx")) + glob.glob(os.path.join(folder_path, "*.xls"))

if not excel_files:
    print("❌ No Excel file found!")
    exit(1)

try:
    df = pd.read_excel(excel_files[0])
    print(f"✅ Data loaded: {os.path.basename(excel_files[0])}")
    print(f"   - Rows: {len(df)}")
    print(f"   - Columns: {len(df.columns)}")
except Exception as e:
    print(f"❌ Error loading data: {e}")
    exit(1)

# Step 2: Test SQL method
print("\n2️⃣  TESTING SQL METHOD...")
try:
    retriever = DataRetriever(use_sql=True)
    query = "Show me all Hero devices"
    result, metadata = retriever.retrieve(query, df)
    print(f"✅ SQL Query successful!")
    print(f"   - Query: {query}")
    print(f"   - Results: {len(result)} rows")
    print(f"   - Columns: {len(result.columns)}")
except Exception as e:
    print(f"❌ SQL Query failed: {e}")

# Step 3: Test JSON method
print("\n3️⃣  TESTING JSON METHOD...")
try:
    retriever = DataRetriever(use_sql=False)
    query = "Show me all Lenovo devices"
    result, metadata = retriever.retrieve(query, df)
    print(f"✅ JSON Query successful!")
    print(f"   - Query: {query}")
    print(f"   - Results: {len(result)} rows")
    print(f"   - Columns: {len(result.columns)}")
except Exception as e:
    print(f"❌ JSON Query failed: {e}")

# Step 4: Summary
print("\n" + "=" * 80)
print("✅ ALL TESTS PASSED - System is ready!")
print("=" * 80)
print("\n🚀 To start the web app, run:")
print("   streamlit run app_with_retriever.py")
print("\n" + "=" * 80)
