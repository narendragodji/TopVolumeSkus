# quick_test.py
"""
Quick test to see your data and columns
"""

import pandas as pd
import os
import glob

# Look for data files in current folder
folder_path = os.getcwd()

print(f"Looking for data files in: {folder_path}\n")

# Look for CSV files
csv_files = glob.glob(os.path.join(folder_path, "*.csv"))
excel_files = glob.glob(os.path.join(folder_path, "*.xlsx")) + glob.glob(os.path.join(folder_path, "*.xls"))

if csv_files:
    print(f"Found CSV files: {csv_files}\n")
    for csv_file in csv_files:
        df = pd.read_csv(csv_file)
        print(f"📄 File: {os.path.basename(csv_file)}")
        print(f"Rows: {len(df)}, Columns: {len(df.columns)}\n")
        print("Column Names:")
        for i, col in enumerate(df.columns.tolist(), 1):
            print(f"  {i}. {col}")
        print("\nFirst few rows:")
        print(df.head())
        print("\n" + "="*80 + "\n")

if excel_files:
    print(f"Found Excel files: {excel_files}\n")
    for excel_file in excel_files:
        try:
            df = pd.read_excel(excel_file)
            print(f"📊 File: {os.path.basename(excel_file)}")
            print(f"Rows: {len(df)}, Columns: {len(df.columns)}\n")
            print("Column Names:")
            for i, col in enumerate(df.columns.tolist(), 1):
                print(f"  {i}. {col}")
            print("\nFirst few rows:")
            print(df.head())
            print("\n" + "="*80 + "\n")
        except Exception as e:
            print(f"Error reading {excel_file}: {e}")

if not csv_files and not excel_files:
    print("❌ No CSV or Excel files found in the folder!")
    print("Please place your data file here and try again.")
