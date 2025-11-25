import os
import streamlit as st
from openai import AzureOpenAI
import pandas as pd
import pandasql as ps
import re
from context import DATA_DICTIONARY # Import the detailed context
from azure.identity import ManagedIdentityCredential, DefaultAzureCredential
from token_manager import TokenManager

_client = None
sql_deployment = "Brick"
_azure_endpoint = "https://fordmustang.openai.azure.com/"
_api_version = "2024-12-01-preview"


def get_azure_client():
    """
    Lazily initializes and returns the Azure OpenAI client.
    Ensures the same cached token is reused across modules.
    """
    global _client

    if _client is not None:
        return _client

    try:
        token = TokenManager().get_token()
        _client = AzureOpenAI(
            azure_ad_token=token,
            api_version=_api_version,
            azure_endpoint=_azure_endpoint
        )
        print("✅ Azure client initialized successfully.")
        return _client
    except Exception as e:
        st.error(f"❌ Failed to initialize Azure client: {e}")
        return None

def get_sql_from_llm(user_question: str, df_columns: list) -> str:
    """
    Builds a prompt using the detailed data dictionary and asks the AI 
    to convert a user's question into an SQL query.
    """
    client = get_azure_client()
    if not client or not sql_deployment:
        return "SELECT 'Azure client not configured. Please check your secrets.toml file.' AS Error;"

    # Format the data dictionary for the prompt
    column_descriptions = "\n".join([f"- {col}: {desc}" for col, desc in DATA_DICTIONARY.items() if col in df_columns])
    
    context_prompt = f"""
    You are an expert data analyst specializing in writing SQL queries for a pandasql (SQLite) environment.
    Your goal is to understand the user's question and generate a single valid SQL query that directly answers it.

    The table is named 'df'. It contains product review data with the following columns:
    {column_descriptions}

    --- CRITICAL RULES ---
    1. The table name MUST be 'df'.
    2. The SQL query MUST ALWAYS be syntactically valid for SQLite (used by pandasql).
    3. The query MUST directly address the user's question:
    - If the question asks for specific data → generate a filtering query:
        SELECT * FROM df WHERE <conditions>;
    - If the question asks for an aggregate, summary, or metric → generate an aggregation query:
        SELECT <aggregation_expression> FROM df WHERE <conditions>;
    - If the user compares two or more categories (e.g., compare HP vs Dell) → use multiple conditions in WHERE or CASE.
    4. The WHERE clause MUST be generated based on the user’s question intent.
    5. All text comparisons in WHERE clauses MUST be case-insensitive using UPPER(), e.g.:
    UPPER("OEM") LIKE UPPER('%Dell%')
    6. If a column name contains spaces or special characters, enclose it in double quotes (") — NOT backticks (`).
    7. Use LIKE with wildcards for flexible string matching, e.g.:
    UPPER("Processor Generation") LIKE UPPER('%i7%')
    ⚠️ Exception: Do NOT use LIKE for columns such as "Hero" or "Non Hero" — use exact matching (=) instead.
    8. Hardware references:
    - Use "Processor Generation" when referring to CPU models (e.g., "Core i5-1334U").
    - Use "SiliconFamily" when referring to families (e.g., "Raptor Lake", "Alder Lake").
    - Treat ARM-based processors as equivalent to "Qualcomm".
    9. Be flexible — for detailed models (e.g., "Radeon 680M"), include fallback conditions using LIKE and UPPER().
    10. The query should ONLY include columns relevant to the question intent.
    11. NEVER include GROUP BY, ORDER BY, UNION, or subqueries — only single-level SELECT statements.
    12. NEVER use backticks (`); always use double quotes (").
    13. When the question involves metrics like “average”, “total”, “count”, or “how many”, generate aggregation functions such as:
        - AVG(column)
        - SUM(column)
        - COUNT(column)
        - MIN(column)
        - MAX(column)
        Include WHERE filters if applicable.
    14. When no aggregation intent is detected, default to a filtering query.
    15. The query must aim to **answer the user’s question**, not just apply filters.
        For example:
        - “Show me the average ASP of HP laptops” → SELECT AVG("ASP") FROM df WHERE UPPER("OEM") LIKE UPPER('%HP%');
        - “How many Dell 2-in-1 devices are there?” → SELECT COUNT(*) FROM df WHERE UPPER("OEM") LIKE UPPER('%Dell%') AND UPPER("Form Factor") LIKE UPPER('%2-in-1%');
        - “List all Lenovo devices launched in 2024” → SELECT * FROM df WHERE UPPER("OEM") LIKE UPPER('%Lenovo%') AND UPPER("Launch Year") = '2024';

    16. When using aggregation functions (SUM, AVG, COUNT, etc.) together with categorical columns (e.g., "OEM", "YearQtr"), 
    automatically include a GROUP BY clause for those categorical columns.
    Example:
    SELECT "OEM", SUM("Sum of Units") AS "Hero Device Sales Units"
    FROM df
    WHERE "Hero" = 'Hero'
    GROUP BY "OEM";

    User Question: "{user_question}"

    SQL Query:
    """


    try:
        response = client.chat.completions.create(
            model=sql_deployment,
            messages=[
                {"role": "system", "content": "You are an SQL expert assistant."},
                {"role": "user", "content": context_prompt},
            ],
            max_tokens=800,
            temperature=0.0
        )
        sql_query = response.choices[0].message.content.strip("` \n")
        print(sql_query)
        if sql_query.startswith("sql"):
            sql_query = sql_query[3:].strip()
        return sql_query
    except Exception as e:
        print(f"An error occurred while calling the LLM: {e}")
        return f"SELECT 'Error during SQL generation: {e}' AS Error;"

def filter_data_from_question(user_question: str, df: pd.DataFrame) -> pd.DataFrame:
    """Orchestrates the process of getting and executing the SQL query."""
    raw_sql = get_sql_from_llm(user_question, df.columns.tolist())
    print(f"1. Raw SQL from LLM:\n   {raw_sql}")
    
    try:
        result_df = ps.sqldf(raw_sql, {"df": df})
        print(result_df)
        print("\n2. Successfully executed query.")
        # Reattach embedding from original df using index
        # result_df = result_df.merge(df[["embedding"]], left_index=True, right_index=True)
        print("Before dropping duplicates:", len(result_df))
        # filtered_df_unique = result_df.drop_duplicates(subset=['Sentence'])
        # print("After dropping duplicates:", len(filtered_df_unique))
        return result_df
    except Exception as e:
        print(f"The generated SQL query failed: {e}")
        return pd.DataFrame([{"Error": f"The generated SQL query failed: {e}"}])