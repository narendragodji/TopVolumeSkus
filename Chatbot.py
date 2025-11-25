# Unified_Chatbot.py

import streamlit as st
import lancedb
import pandas as pd
import numpy as np
import numbers
import base64
import plotly.graph_objects as go
import plotly.express as px

# Custom modules
from filtering import filter_data_from_question
from openai import AzureOpenAI
from azure.identity import ManagedIdentityCredential, DefaultAzureCredential
from token_manager import TokenManager

token = TokenManager().get_token()

client = AzureOpenAI(
    azure_endpoint="https://fordmustang.openai.azure.com/",
    azure_ad_token= token,
    api_version="2024-12-01-preview"
)

from filtering import filter_data_from_question, get_sql_from_llm  # update filename accordingly

# --- Configure Streamlit page ---
st.set_page_config(page_title="AI SQL Filter", layout="wide")

# --- Title and Description ---
st.title("🧠 AI-Powered SQL Filter using Azure OpenAI")
st.markdown("""
Enter your natural language question (e.g., *"Show all Dell laptops with Ryzen 7 processors"*).  
The app will automatically generate a SQL query and display the filtered results.
""")

# --- Manually read CSV (replace with your file path) ---
CSV_PATH = r"Hero SKU Analysis.csv"  # 🔁 change path as needed

try:
    df = pd.read_csv(CSV_PATH)
    st.success(f"✅ Loaded dataset from: {CSV_PATH}")
    st.write(f"**Rows:** {len(df)} | **Columns:** {len(df.columns)}")
    st.dataframe(df.head(), width='stretch')
except Exception as e:
    st.error(f"❌ Failed to read CSV file. Error: {e}")
    st.stop()

# --- User Question Input ---
user_question = st.text_input("💬 Ask your question:", placeholder="e.g., Show all Lenovo devices launched in 2024")

# --- Run Query Button ---
if st.button("🔍 Run Query"):
    if not user_question.strip():
        st.warning("Please enter a valid question.")
    else:
        with st.spinner("Generating SQL query and filtering data... ⏳"):
            try:
                # Generate SQL query from LLM
                sql_query = get_sql_from_llm(user_question, df.columns.tolist())
                
                st.subheader("🧩 Generated SQL Query")
                st.code(sql_query, language="sql")

                # Execute and filter results
                result_df = filter_data_from_question(user_question, df)

                if "Error" in result_df.columns:
                    st.error(result_df["Error"].iloc[0])
                elif result_df.empty:
                    st.warning("No matching records found for your query.")
                else:
                    st.success(f"✅ Found {len(result_df)} matching rows.")
                    st.dataframe(result_df, width='stretch')

            except Exception as e:
                st.error(f"⚠️ An error occurred: {e}")
