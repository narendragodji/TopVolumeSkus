"""
LLM-based summarizer that uses sqlrows memory:
- last_sql_df           → aggregated result
- source_rows_df        → raw underlying rows
- last_where_clause     → last WHERE clause
- last_sql_query        → last SQL text
"""

import json
import re
import sqlrows
import pandas as pd
from openai import AzureOpenAI
from token_manager import TokenManager


# ---------------------------------------------------------
# Create Azure summarizer client
# ---------------------------------------------------------
def create_summarizer_client():
    token = TokenManager().get_token()
    return AzureOpenAI(
        azure_endpoint="https://fordmustang.openai.azure.com/",
        azure_ad_token=token,
        api_version="2024-12-01-preview",
    )


# ---------------------------------------------------------
# Detect SKU-level result
# ---------------------------------------------------------
def _is_sku_level(df):
    cols = [c.lower() for c in df.columns]
    return (
        "sku" in cols
        or "subfamily" in cols
        or "model" in cols
        or "product" in cols
    )


# ---------------------------------------------------------
# Detect weekly columns
# ---------------------------------------------------------
def _extract_week_columns(df):
    week_cols = [c for c in df.columns if "w" in c.lower() or "week" in c.lower()]
    asp_week_cols = [c for c in week_cols if "asp" in c.lower()]
    vol_week_cols = [c for c in week_cols if "vol" in c.lower() or "qty" in c.lower()]
    return week_cols, asp_week_cols, vol_week_cols


# ---------------------------------------------------------
# Clean DataFrame before passing to LLM
# ---------------------------------------------------------
def _clean_df_for_llm(df):
    clean = df.copy()
    for col in clean.columns:
        col_values = (
            clean[col]
            .astype(str)
            .replace({"\n": " ", "\r": " ", "\t": " "}, regex=False)
        )

        # Fix no-space merges like "650and"
        col_values = col_values.str.replace(r"(?<=\d)(?=[A-Za-z])", " ", regex=True)
        col_values = col_values.str.replace(r"(?<=[A-Za-z])(?=\d)", " ", regex=True)

        # Fix 513to824 → 513 to 824
        col_values = col_values.str.replace(r"(?<=\d)(?=to\d)", " ", regex=True)

        # Fix camelCase merges
        col_values = col_values.str.replace(r"([a-z])([A-Z])", r"\1 \2", regex=True)

        # Remove double spaces
        col_values = col_values.str.replace("  ", " ", regex=False)

        clean[col] = col_values.str.strip()

    return clean


def _build_summary_prompt(
    result_df,
    raw_df,
    metadata,
    intent,
    last_sql_query,
    last_where_clause,
):

    # Clean previews
    clean_result = _clean_df_for_llm(result_df.head(20))
    clean_raw = _clean_df_for_llm(raw_df.head(20))

    result_preview = clean_result.to_dict(orient="records")
    raw_preview = clean_raw.to_dict(orient="records")

    # SKU detection
    sku_level = _is_sku_level(result_df)
    week_cols, asp_week_cols, vol_week_cols = _extract_week_columns(result_df)

    # SKU rules section added when applicable
    sku_rules = ""
    if sku_level:
        sku_rules = f"""
===========================
SKU-LEVEL RULES
===========================
- ALWAYS identify Hero / Non-Hero classification using "Hero/NH" or "Rev Sum".
- ALWAYS state the exact classification (e.g., "Non Hero Non Gaming Notebook").
- ALWAYS include weekly ASP and weekly Volume trend lines if weekly columns exist.

Detected Weekly Columns: {week_cols}
Detected Weekly ASP Columns: {asp_week_cols}
Detected Weekly Volume Columns: {vol_week_cols}

Trend Examples (format to follow):
- "ASP increased from 623.50 in Week 1 to 655.75 in Week 4."
- "Volume rose from 2,150 units in Week 1 to 11,583 units in Week 4."
"""


    # =============================================================
    # NEW, IMPROVED, PROFESSIONAL SUMMARY PROMPT
    # =============================================================
    prompt = f"""
You are a senior data analyst assistant.

Your goal is to generate a **clean, structured, business-ready summary** of the SQL results.

The summary MUST be formatted into clear sections:
1. Key Highlights
2. Detailed Insights
3. Hero / Non-Hero Classification (if SKU-level)
4. Weekly ASP & Volume Trends (if available)
5. Business Implications
6. Conclusion

The output must be **highly readable**, like an executive briefing or a slide summary.
Do NOT include SQL, JSON, raw data structures, or technical details unless needed for context.

===========================
USER INTENT
===========================
{intent}

===========================
SQL QUERY EXECUTED
===========================
{last_sql_query}

===========================
WHERE CLAUSE
===========================
{last_where_clause}

===========================
FINAL RESULT (after GROUP BY / filters)
Rows Returned: {len(result_df)}
Preview of Aggregated Rows:
{json.dumps(result_preview, indent=2)}

===========================
RAW UNDERLYING ROWS
Rows Considered: {len(raw_df)}
Preview of Source Rows:
{json.dumps(raw_preview, indent=2)}

===========================
SUMMARY STYLE REQUIREMENTS
===========================
Your output MUST follow this structure:

### Key Highlights
- 3–6 bullets summarizing the most important metrics (ASP, Volume, Discounts, etc.).

### Detailed Insights
- Compare ASPs, volumes, discounts.
- Identify top performers.
- Identify low performers.
- Identify key drivers.

### Hero vs Non-Hero (Only if SKU-level)
- State Hero/NH classification for all relevant SKUs.
- Use exact text from the data ("Non Hero", "Non Hero Non Gaming Notebook", etc.).

### Weekly Trends (Only if weekly columns exist)
- Show ASP and Volume trends across available weeks.
- Identify rising/falling patterns.

### Business Implications
- What this means for pricing, demand, promotions, strategy.

### Conclusion
- A short wrap-up with the main takeaway.

===========================
SUMMARY STYLE REQUIREMENTS
===========================
Your output MUST follow this structure:

Key Highlights:
- Use plain bullet points.
- No bold text.
- No italics.
- No markdown symbols (no *, **, ###, etc).

Detailed Insights:

Use plain bullet points.
- No bold text.
- No italics.
- No markdown symbols (no *, **, ###, etc).
Describe ASPs, volumes, discounts, performance drivers in plain text.

Hero vs Non-Hero (Only if SKU-level):
State Hero/NH classification for all relevant SKUs.
Use exact text from the data (Non Hero, Non Hero Non Gaming Notebook, etc).

Weekly Trends (Only if weekly columns exist):
Describe ASP and Volume trends across available weeks using plain sentences.

Business Implications:
Write clear business recommendations without using markdown formatting.

Conclusion:
A short wrap-up with the main takeaway.

Formatting Rules:
- Do NOT use any markdown formatting (no *, **, ###, -, #).
- HEADINGS must be plain text followed by a colon (e.g., Key Highlights:).
- Bullet points should use "-" only at the start of the line, not for styling words.
- Do NOT bold or italicize anything.
- Do NOT use HTML.
- Do NOT add any decorative symbols.
- Do NOT merge numbers and words.
- Fix all malformed text from previews.

{sku_rules}

Start now.
"""

    return prompt

# ---------------------------------------------------------
# Main summarization function
# ---------------------------------------------------------
def summarize_results(
    result_df,
    metadata,
    full_df=None,
    intent=None,
    client=None,
):

    if result_df.empty:
        return {"summary": "No results found.", "df": result_df}

    raw_df = sqlrows.source_rows_df
    last_sql_query = sqlrows.last_sql_query
    last_where_clause = sqlrows.last_where_clause

    if client is None:
        client = create_summarizer_client()

    prompt = _build_summary_prompt(
        result_df=result_df,
        raw_df=raw_df,
        metadata=metadata,
        intent=intent,
        last_sql_query=last_sql_query,
        last_where_clause=last_where_clause,
    )

    response = client.chat.completions.create(
        model="Brick",
        messages=[{"role": "user", "content": prompt}],
        max_completion_tokens=3500,
        temperature=0.1,
    )

    try:
        summary_text = response.choices[0].message.content
    except:
        summary_text = "Summary generation failed."

    summary_text = _postprocess_summary_text(summary_text)

    return {
        "summary": summary_text,
        "df": result_df
    }


# ---------------------------------------------------------
# Post-processing (NO COLORS)
# ---------------------------------------------------------
def _postprocess_summary_text(text):

    # Fix number-word merges
    text = re.sub(r"(?<=\d)(?=[A-Za-z])", " ", text)
    text = re.sub(r"(?<=[A-Za-z])(?=\d)", " ", text)

    # Remove bad spaces in decimals: 688. 67 -> 688.67
    text = re.sub(r"(\d+)\.\s+(\d+)", r"\1.\2", text)

    # Remove bad spaces in thousands: 141, 553 -> 141,553
    text = re.sub(r"(\d+),\s+(\d+)", r"\1,\2", text)

    # Add space after punctuation ONLY when not between digits
    text = re.sub(r"(?<=[A-Za-z])([.,;:!?])(?=\S)", r"\1 ", text)

    # Remove double spaces
    text = re.sub(r"\s{2,}", " ", text)

    return text.strip()
