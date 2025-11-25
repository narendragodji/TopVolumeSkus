"""
Streamlit application with SQL-only DataRetriever
Fetches rows based on natural language queries using Azure OpenAI
Simplified UI with example questions and chat box
"""

import streamlit as st
import pandas as pd
import datetime
import hashlib
from functools import lru_cache

from data_retriever import DataRetriever
from summarizer import summarize_results, create_summarizer_client
from intent_detector import detect_intent_llm
import sqlrows


# ---------------------------------------
# Initialize summarizer client once
# ---------------------------------------
summarizer_client = create_summarizer_client()


# ---------------------------------------
# Safe Retriever Wrapper
# ---------------------------------------
def safe_retrieve(user_query, df):
    """Run retriever.retrieve() and auto-refresh token on 401."""
    retriever = st.session_state.retriever_sql

    try:
        return retriever.retrieve(user_query, df)

    except Exception as e:
        if "401" in str(e) or "Unauthorized" in str(e):
            st.warning("🔐 Token expired. Renewing Azure access token...")
            st.session_state.retriever_sql = DataRetriever(use_sql=True)
            retriever = st.session_state.retriever_sql
            return retriever.retrieve(user_query, df)
        else:
            raise e


# ---------------------------------------
# Page Config
# ---------------------------------------
st.set_page_config(
    page_title="🤖 AI Data Retriever",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ---------------------------------------
# Auto-load CSV/Excel from folder
# ---------------------------------------
@st.cache_data(show_spinner=False)
def load_data_from_folder(target_prefix: str = "TopVolumeDrivers"):
    """Load the TopVolumeDrivers Excel file if present, else fallback to first Excel/CSV.

    Args:
        target_prefix: Leading portion of the filename to prioritize.
    Returns:
        (DataFrame|None, filename|None)
    """
    import os
    import glob

    folder_path = os.getcwd()

    # Gather candidates
    excel_files = glob.glob(os.path.join(folder_path, "*.xlsx")) + \
                  glob.glob(os.path.join(folder_path, "*.xls"))
    csv_files = glob.glob(os.path.join(folder_path, "*.csv"))

    # 1. Try to find explicit TopVolumeDrivers file (case-insensitive contains)
    prioritized = [f for f in excel_files if os.path.basename(f).lower().startswith(target_prefix.lower())]
    if not prioritized:
        # also handle odd double-extension like .csv.xlsx
        prioritized = [f for f in excel_files if target_prefix.lower() in os.path.basename(f).lower()]

    if prioritized:
        file_path = prioritized[0]
        try:
            df = pd.read_excel(file_path)
        except Exception:
            # In rare case of mixed extension, try read_csv
            try:
                df = pd.read_csv(file_path)
            except Exception:
                return None, None
        return df, os.path.basename(file_path)

    # 2. Fallback to first excel
    if excel_files:
        file_path = excel_files[0]
        try:
            return pd.read_excel(file_path), os.path.basename(file_path)
        except Exception:
            pass

    # 3. Fallback to first csv
    if csv_files:
        file_path = csv_files[0]
        try:
            return pd.read_csv(file_path), os.path.basename(file_path)
        except Exception:
            pass

    return None, None


# ---------------------------------------
# Initialize session state
# ---------------------------------------
@st.cache_resource(show_spinner=False)
def get_retriever():
    return DataRetriever(use_sql=True)

if "retriever_sql" not in st.session_state:
    st.session_state.retriever_sql = get_retriever()

if "dataframe" not in st.session_state:
    with st.spinner("📂 Loading TopVolumeDrivers (or fallback)..."):
        df, filename = load_data_from_folder()
        st.session_state.dataframe = df
        st.session_state.data_filename = filename
    if df is None:
        st.error("❌ No suitable data file found. Expected a file starting with 'TopVolumeDrivers'.")

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "query_cache" not in st.session_state:
    st.session_state.query_cache = {}


# ---------------------------------------
# Header
# ---------------------------------------
st.title("🤖 AI Data Retriever")
st.markdown("Ask questions about your data in plain English")


# ---------------------------------------
# SIDEBAR — Dataset Information
# ---------------------------------------
with st.sidebar:
    st.header("Data Information")

    if st.session_state.dataframe is None:
        st.error("No CSV or Excel file found in this folder")
    else:
        df = st.session_state.dataframe
        filename = st.session_state.data_filename

        st.success(f"✅ Data Loaded: {filename}")
        st.write(f"**Rows:** {len(df)}")
        st.write(f"**Columns:** {len(df.columns)}")


        preview_df = df.head(10)
        with st.expander("Preview Data (First 10 rows)"):
            st.dataframe(preview_df, use_container_width='stretch')


# ---------------------------------------
# MAIN PAGE
# ---------------------------------------
if st.session_state.dataframe is None:
    st.warning("No data found. Please place a CSV/Excel file in this folder and refresh.")
else:
    df = st.session_state.dataframe
    left, right = st.columns([1, 1])

    # ----------------------------
    # LEFT — Data Preview
    # ----------------------------
    with left:
        preview_df = df.head(10)
        st.subheader("Data Preview (First 10 Rows)")
        st.dataframe(preview_df, use_container_width='stretch')

        st.subheader("Data Information")
        st.write(f"**File:** {st.session_state.data_filename}")
        st.write(f"**Rows:** {len(df)}")
        st.write(f"**Columns:** {len(df.columns)}")

        with st.expander("View Column Names"):
            st.write(list(df.columns))

    # ----------------------------
    # RIGHT — CHATBOT
    # ----------------------------
    with right:
        st.subheader("Chatbot")

        chat_container = st.container()

        # Render history (old → new)
        with chat_container:
            # Render only last N messages to reduce UI/render overhead
            MAX_MESSAGES = 15
            for chat in st.session_state.chat_history[-MAX_MESSAGES:]:

                # USER MESSAGE
                with st.chat_message("user"):
                    st.write(chat["query"])

                # ASSISTANT MESSAGE
                with st.chat_message("assistant"):
                    # Display dataframe if stored
                    # Only show DataFrame for the most recent message to save time
                    if chat is st.session_state.chat_history[-1] and "df" in chat and chat["df"] is not None:
                        st.dataframe(chat["df"], use_container_width='stretch')
                        # Provide CSV download for this result
                        import io
                        csv_buf = io.StringIO()
                        try:
                            chat["df"].to_csv(csv_buf, index=False)
                            st.download_button(
                                label="Download Result CSV",
                                data=csv_buf.getvalue(),
                                file_name=f"query_result_{chat['time'].replace(':','-')}.csv",
                                mime="text/csv"
                            )
                        except Exception:
                            st.caption("CSV export failed.")

                    st.write(chat["answer"])
                    st.caption(chat["time"])

        # Chat input box
        with st.form(key="chat_form", clear_on_submit=True):
            user_query = st.text_input(
                "Type your question...",
                placeholder="Press Enter or click Send"
            )
            submitted = st.form_submit_button("Send")

        # Process message
        if submitted and user_query.strip():
            with st.spinner("🔄 Processing your query..."):
                try:
                    # Query caching to avoid repeated LLM + SQL generation
                    cache_key = hashlib.sha256(user_query.encode('utf-8')).hexdigest()
                    if cache_key in st.session_state.query_cache:
                        cached = st.session_state.query_cache[cache_key]
                        result_df = cached["result_df"].copy()
                        metadata = cached["metadata"].copy()
                    else:
                        result_df, metadata = safe_retrieve(user_query, df)

                    # Intent detection
                    intent = detect_intent_llm(summarizer_client, user_query)

                    # Summarization
                    output = summarize_results(
                        result_df,
                        metadata,
                        full_df=df,
                        intent=intent,
                        client=summarizer_client
                    )

                    answer = output["summary"]
                    df_to_show = output["df"]

                    # Store in query cache
                    if cache_key not in st.session_state.query_cache:
                        st.session_state.query_cache[cache_key] = {
                            "result_df": result_df,
                            "metadata": metadata,
                            "intent": intent,
                            "summary": answer,
                        }

                    # --- Store actual rows used for this query ---
                    sql_query = metadata.get('sql_query', user_query)
                    query_id = hashlib.sha256(sql_query.encode('utf-8')).hexdigest()
                    sqlrows.last_sql_df = result_df.copy()
                    sqlrows.last_sql_query = sql_query
                    # Optionally, store pre-aggregation rows if available
                    sqlrows.source_rows_df = ...
                    sqlrows.last_where_clause = ...

                except Exception as e:
                    answer = f"❌ Error: {str(e)}"
                    df_to_show = None

            # Save into chat history
            st.session_state.chat_history.append({
                "query": user_query,
                "answer": answer,
                "df": df_to_show,
                "time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            })

            st.rerun()
