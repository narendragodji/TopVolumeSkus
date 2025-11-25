# data_retriever.py
"""
Advanced Data Retriever using OpenAI & SQL
Fetches rows from DataFrame based on natural language queries.
Integrates with token_manager for Azure AD authentication.
Supports both SQL-based and JSON-based filtering approaches.
"""

import pandas as pd
import json
import pandasql as ps
import re
from typing import Dict, List, Tuple, Any, Optional
from openai import AzureOpenAI
from token_manager import TokenManager
from context import DATA_DICTIONARY

# Add openpyxl for Excel support
try:
    import openpyxl
except ImportError:
    pass


class DataRetriever:
    """
    A retriever that uses Azure OpenAI to understand user queries
    and fetch relevant rows from a DataFrame.
    """

    FISCAL_QUARTERS_FY26 = {
        "Q1": ["Jul '26", "Aug '26", "Sep '26"],
        "Q2": ["Oct '26", "Nov '26", "Dec '26"],   # NOT IN DATA
        "Q3": ["Jan '27", "Feb '27", "Mar '27"],   # NOT IN DATA
        "Q4": ["Apr '27", "May '27", "Jun '27"]    # NOT IN DATA
    }

    # ------------------------------------------------------------------------------
    # VALID WEEK COLUMNS IN THE DATASET
    # ------------------------------------------------------------------------------
    VALID_WEEKS = {
        "Jul '26": [
            "July '26 W1 Vol", "July '26 W2 Vol", "July '26 W3 Vol",
            "July '26 W4 Vol", "July '26 W5 Vol"
        ],
        "Aug '26": [
            "Aug '26 W1 Vol", "Aug '26 W2 Vol",
            "Aug '26 W3 Vol", "Aug '26 W4 Vol"
        ],
        "Sep '26": [
            "Sept '26 W1 Vol", "Sept '26 W2 Vol",
            "Sept '26 W3 Vol", "Sept '26 W4 Vol"
        ]
    }

    # ------------------------------------------------------------------------------
    # Extract valid weeks for quarter
    # ------------------------------------------------------------------------------
    def get_valid_weeks_for_quarter(self, fy: str, quarter: str) -> list:
        """
        Convert fiscal quarter (e.g., 'Q1') into a list of WEEK COLUMNS
        that actually exist in the dataset.

        If FY is not FY26 → return [] because only FY26 weeks exist.
        """

        if fy != "FY26":
            return []

        months = self.FISCAL_QUARTERS_FY26.get(quarter, [])

        valid_weeks = []
        for m in months:
            if m in self.VALID_WEEKS:
                valid_weeks.extend(self.VALID_WEEKS[m])

        return valid_weeks


    
    def __init__(self, use_sql: bool = True):
        """
        Initialize the retriever with Azure OpenAI client and token manager.
        
        Args:
            use_sql: If True, use SQL-based filtering; if False, use JSON-based filtering
        """
        self.token_manager = TokenManager()
        self.client = AzureOpenAI(
            azure_endpoint="https://fordmustang.openai.azure.com/",
            azure_ad_token=self.token_manager.get_token(),
            api_version="2024-12-01-preview"
        )
        self.model = "Brick"  # SQL generation model
        self.gpt_model = "gpt-4-turbo"  # JSON filtering model
        self.data_dictionary = DATA_DICTIONARY
        self.use_sql = use_sql
    
    

    def _refresh_token_if_needed(self):
        """Refresh Azure token if it's about to expire."""
        token = self.token_manager.get_token()
        if token:
            self.client.azure_ad_token = token
    
    # ==================== SQL-BASED FILTERING ====================
    
    def _build_sql_context_prompt(self, df_columns: List[str]) -> str:
        """
        Build a comprehensive SQL generation prompt with data dictionary.
        
        Args:
            df_columns: List of available column names
            
        Returns:
            System prompt string for SQL generation
        """
        # Format the data dictionary for the prompt
        column_descriptions = "\n".join(
            [f"- {col}: {desc}" for col, desc in self.data_dictionary.items() if col in df_columns]
        )

        context_prompt = f"""
    You are an expert data analyst specializing in writing SQL queries for a pandasql (SQLite) environment.
    Your job is to convert the user's natural-language question into a correct and efficient SQL query.

    The table is named "df" and contains:
    {column_descriptions}

    ====================================================================
    CRITICAL SQL RULES
    ====================================================================
    1. Table name must be "df"
    2. Use ONLY SQLite-compatible SQL
    3. IMPORTANT — Column names containing single quotes MUST be wrapped in square brackets.
   Examples:
       [July '26 W1 ASP]
       [July '26 W1 Vol]
       [Aug '26 W3 ASP]
       [Sept '26 W4 Vol]

   NEVER use:
       "July '26 W1 ASP"   (this will break)
       'July ''26 W1 ASP'
   
   For all other columns without quotes, double quotes are acceptable.
    4. For text matching:
            UPPER("column") LIKE UPPER('%value%')
    5. For numeric comparisons:
            CAST("column" AS REAL) > 1000
    6. For OEM comparisons:
            (UPPER("OEM") LIKE UPPER('%HP%') OR UPPER("OEM") LIKE UPPER('%Lenovo%'))

    ====================================================================
    SPECIAL RULE — OPP (Opening Price Point)
    ====================================================================
    OPP ALWAYS means the LOWEST selling ASP in the filtered dataset.

    Therefore:
        OPP MUST ALWAYS be computed as:
            MIN(CAST("ASP Avg" AS REAL)) AS opp

    NEVER use:
        AVG("ASP Avg")
        MAX("ASP Avg")
        SUM("ASP Avg")

    If the user mentions:
    - "OPP"
    - "opening price point"
    - "entry price"
    - "lowest ASP"
    - "OPP vs MSRP"

    You MUST generate SQL that includes:

        MIN(CAST("ASP Avg" AS REAL)) AS opp

    Example pattern:
    SELECT 
        MIN(CAST("ASP Avg" AS REAL)) AS opp,
        AVG(CAST(REPLACE(REPLACE("MSRP", '$',''), ',', '') AS REAL)) AS avg_msrp
    FROM df
    WHERE ...

    ====================================================================
    SPECIAL RULE — PRICE BAND COLUMNS
    ====================================================================
    Columns "PB by MSRP" and "PB by ASP" contain TEXT ranges like:
        "700 - 800"
        "1000 - 1100"

    These are NOT numeric fields.

    Extract bounds:

    LOWER bound:
        CAST(SUBSTR("PB by MSRP", 1, INSTR("PB by MSRP",' ') - 1) AS INTEGER)

    UPPER bound:
        CAST(SUBSTR("PB by MSRP", INSTR("PB by MSRP",'-') + 1) AS INTEGER)

    Interpretation:
    ✔ "price band > 800" → compare UPPER BOUND > 800  
    ✔ "price band < 700" → compare LOWER BOUND < 700  
    ✔ "between 600 and 900" → (lower >= 600 AND upper <= 900)

    NEVER do:
        "PB by MSRP" > 800   -- WRONG

    ====================================================================
    INTERPRETING USER INTENT
    ====================================================================
    • "HP non hero" → OEM filter + Hero/NH = Not Hero  
    • "Hero SKUs" → "Hero/NH" = 'Hero'
    • "Non Hero" → "Hero/NH" = 'Not Hero'

    ====================================================================
    FISCAL YEAR & QUARTER LOGIC — STRICT DATASET MATCHING
    ====================================================================

    Your dataset ONLY contains the months:
        "Jul '26", "Aug '26", "Sep '26"

    And ONLY the following week columns exist:
        July '26: W1–W5 Vol/ASP
        Aug '26:  W1–W4 Vol/ASP
        Sept '26: W1–W4 Vol/ASP

    NO OTHER MONTH exists in the data.
    Therefore, ALL of the following months are INVALID:
        "Oct '26", "Nov '26", "Dec '26",
        "Jan '27", "Feb '27", "Mar '27",
        "Apr '27", "May '27", "Jun '27",
        ANY month not equal to "Jul '26", "Aug '26", or "Sep '26".

    ====================================================================
    ABSOLUTE OVERRIDE — INVALID PERIOD MUST RETURN EMPTY RESULT
    ====================================================================
    Fiscal definitions:

        FY26:
            Q1 = Jul '26, Aug '26, Sep '26       VALID
            Q2 = Oct '26, Nov '26, Dec '26        INVALID
            Q3 = Jan '27, Feb '27, Mar '27        INVALID
            Q4 = Apr '27, May '27, Jun '27        INVALID

        FY27:
            Q1–Q4 all reference months that DO NOT exist in data → INVALID

    RULE:
        If the user asks for a fiscal year or quarter where ANY month 
        does NOT appear in the dataset, you MUST return:

            SELECT * FROM df WHERE 1 = 0;

    DO NOT:
        - Fall back to July–Sept data
        - Approximate or guess
        - Partially evaluate the period
        - Sum available months
        - Use any "closest match" logic

    VALID PERIOD (only one):
        Q1 FY26 → use all July '26, Aug '26, Sept '26 weekly columns

    ALL other fiscal periods MUST yield an empty result set.

    ====================================================================
    IMPLEMENTATION RULE
    ====================================================================
    If user query contains:
        "Q2 FY26", "Q3 FY26", "Q4 FY26"
        OR ANY "FY27"
        OR quarters referencing missing months

    You MUST generate exactly this SQL:

        SELECT * FROM df WHERE 1 = 0;

    This takes precedence over ALL other rules.




    Only generate month/week filters using columns that ACTUALLY exist in the dataset.

    VALID monthly/week columns in this dataset are only:

    - "July '26 W1 Vol", "July '26 W2 Vol", "July '26 W3 Vol", "July '26 W4 Vol", "July '26 W5 Vol"
    - "Aug '26 W1 Vol", "Aug '26 W2 Vol", "Aug '26 W3 Vol", "Aug '26 W4 Vol"
    - "Sept '26 W1 Vol", "Sept '26 W2 Vol", "Sept '26 W3 Vol", "Sept '26 W4 Vol"

    NEVER generate filters referencing:
    - Dec ’26
    - Jan ’27
    - Feb ’27
    - Any month NOT present in the DataFrame.

    If fiscal definitions include months not in the dataset, then:
    → Restrict filtering to ONLY the weeks actually available.
    → If no data exists for that fiscal period, return an empty result set.

    ====================================================================
    SPECIAL RULE — ASP STABILITY (no STDDEV, no VARIANCE in SQLite)
    ====================================================================
    SQLite DOES NOT support statistical functions such as:
        STDDEV, STDDEV_POP, STDDEV_SAMP, VARIANCE, CORR, MEDIAN, PERCENTILE.

    If the user asks for:
    - "ASP stability"
    - "week-to-week ASP fluctuation"
    - "stable ASP"
    - "pricing stability"
    - "volatility"
    - "week over week ASP change"
    - "ASP consistency"

    YOU MUST compute stability using ONLY valid SQLite math:

    VALID METHODS:

    1) AVERAGE ABSOLUTE WEEK-TO-WEEK CHANGE (recommended):
       (
         ABS(W2 - W1) +
         ABS(W3 - W2) +
         ABS(W4 - W3)
       ) / 3 AS asp_stability

    2) RANGE METHOD:
       (MAX(W1, W2, W3, W4) - MIN(W1, W2, W3, W4)) AS asp_range

    LOWER VALUE = more stable.

    NEVER USE:
        STDDEV(...)
        VARIANCE(...)
        MEDIAN(...)
        PERCENTILE(...)
        CORR(...)

    ====================================================================
    MULTI-SKU LOGIC FOR OPP / MSRP ANALYSIS
    ====================================================================

    When the user asks ANY question involving:
    - “volume at OPP”
    - “volume at MSRP”
    - “compare OPP vs MSRP”
    - “sold most volume at lowest ASP”
    - “sold most volume at highest MSRP”
    - “volume at opening price point”
    - “entry price vs MSRP”

    You MUST apply the following rules:

    --------------------------------------------------------
    1) NEVER collapse SKUs unless user explicitly asks.
    --------------------------------------------------------
    DO NOT use:
        LIMIT 1
        TOP 1
    unless the user clearly says:
        “which ONE”
        “top 1”
        “the single highest”
        “the leading SKU”

    Otherwise:
        → Return ALL SKUs or SubFamilies that meet the criteria.

    --------------------------------------------------------
    2) GROUP BY depends on user intent.
    --------------------------------------------------------
    If user mentions:
    - “SKU”, “model”, “device” → GROUP BY "SKU"
    - “subfamily” → GROUP BY "SubFamily"
    - “OEM brand comparison” → GROUP BY "OEM"
    If user does NOT specify: 
        → Default GROUP BY "SKU"

    --------------------------------------------------------
    3) Correct interpretation of OPP.
    --------------------------------------------------------
    OPP MUST ALWAYS mean:
        MIN(CAST("ASP Avg" AS REAL))
    computed PER SKU (or per group).

    DO NOT compute one global MIN for the full dataset and apply it everywhere.

    Correct:
        SELECT "SubFamily
", MIN(ASP) AS opp
        FROM df
        WHERE condition...
        GROUP BY "SubFamily
"

    --------------------------------------------------------
    4) Correct interpretation of “volume at OPP”.
    --------------------------------------------------------
    Volume at OPP means:
    Count ONLY the rows for a SKU where ASP equals its own OPP value.

    Correct expression:
        CASE WHEN CAST("ASP Avg" AS REAL) = sku_opp THEN CAST("Total Vol." AS INTEGER) END

    If floating-point precision is a concern:
        ABS(ASP - opp) < 0.01

    --------------------------------------------------------
    5) Correct interpretation of “volume at MSRP”.
    --------------------------------------------------------
    Compute MSRP as numeric:
        CAST(REPLACE(REPLACE("MSRP", '$',''), ',', '') AS REAL)

    Find MAX MSRP per SKU:
        MAX(msrp_numeric)

    Then compute volume at MSRP:
        CASE WHEN msrp_numeric = sku_max_msrp THEN Total Vol ELSE 0 END

    --------------------------------------------------------
    6) Query must return BOTH:
    - volume_at_opp
    - volume_at_msrp
    for each SKU.

    --------------------------------------------------------
    7) NEVER merge OPP and MSRP logic incorrectly.
    --------------------------------------------------------

    --------------------------------------------------------
    8) Example structure you MUST follow:
    --------------------------------------------------------

    WITH sku_prices AS (
        SELECT
            "SubFamily",
            MIN(CAST("ASP Avg" AS REAL)) AS opp,
            MAX(CAST(REPLACE(REPLACE("MSRP", '$',''), ',', '') AS REAL)) AS max_msrp
        FROM df
        WHERE <filters>
SubFamily
    ),
    final AS (
        SELECT
            df."SubFamily
",
            sku_prices.opp,
            sku_prices.max_msrp,
            SUM(
                CASE WHEN ABS(CAST("ASP Avg" AS REAL) - sku_prices.opp) < 0.01
                    THEN CAST("Total Vol." AS INTEGER) ELSE 0 END
            ) AS volume_at_opp,
            SUM(
                CASE WHEN ABS(
                        CAST(REPLACE(REPLACE("MSRP", '$',''), ',', '') AS REAL)
                        - sku_prices.max_msrp
                    ) < 0.01
                    THEN CAST("Total Vol." AS INTEGER) ELSE 0 END
            ) AS volume_at_msrp
        FROM df
        JOIN sku_prices ON df."SubFamily
" = sku_prices."SKU"
        WHERE <same filters>
        GROUP BY df."SubFamily
", sku_prices.opp, sku_prices.max_msrp
    )

    SELECT *
    FROM final
    ORDER BY volume_at_opp DESC;



    ====================================================================
    OUTPUT RULE
    ====================================================================
    Return ONLY the SQL query. NO explanations, NO markdown.
    """

        return context_prompt
    

    
    def _generate_sql_query(self, user_query: str, df_columns: List[str]) -> str:
        """
        Generate SQL query from natural language using OpenAI.
        
        Args:
            user_query: Natural language query from user
            df_columns: List of available column names
            
        Returns:
            SQL query string
        """
        self._refresh_token_if_needed()
        
        context_prompt = self._build_sql_context_prompt(df_columns)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": context_prompt},
                    {"role": "user", "content": f"User query: {user_query}"}
                ],
                temperature=0,
                max_tokens=1500
            )
            
            sql_query = response.choices[0].message.content.strip("` \n")
            
            # Clean up if model returns 'sql' prefix
            if sql_query.startswith("sql"):
                sql_query = sql_query[3:].strip()
            
            print(f"✅ Generated SQL Query:\n{sql_query}\n")
            return sql_query
            
        except Exception as e:
            print(f"❌ Error generating SQL: {e}")
            raise
    
    def _execute_sql_query(self, sql_query: str, dataframe: pd.DataFrame) -> pd.DataFrame:
        """
        Execute SQL query on DataFrame using pandasql.
        
        Args:
            sql_query: SQL query to execute
            dataframe: DataFrame to query
            
        Returns:
            Result DataFrame
        """
        try:
            result_df = ps.sqldf(sql_query, {"df": dataframe})
            print(f"✅ Query executed successfully. Rows returned: {len(result_df)}\n")
            return result_df
        except Exception as e:
            print(f"❌ Error executing SQL query: {e}")
            raise
    
    
    def _build_system_prompt(self, dataframe: pd.DataFrame) -> str:
        """
        Build a comprehensive system prompt with data dictionary and available columns.
        
        Args:
            dataframe: The DataFrame to query
            
        Returns:
            System prompt string
        """
        available_columns = dataframe.columns.tolist()
        data_dict_str = json.dumps(self.data_dictionary, indent=2)
        
        system_prompt = f"""
        You are an expert data analyst assistant. You interpret natural-language questions 
        and translate them into a structured JSON plan for filtering, aggregating, and analyzing a dataset.

        AVAILABLE COLUMNS AND THEIR MEANINGS:
        {data_dict_str}

        DATASET OVERVIEW:
        - Total rows: {len(dataframe)}
        - Total columns: {len(available_columns)}
        - Available columns: {available_columns}
        - Data types: {dict(dataframe.dtypes).items()}

        ======================================================================
        YOUR TASK
        ======================================================================
        Given a user’s natural-language question, determine:
        1. Relevant columns
        2. Filters that should apply
        3. Required aggregations (SUM, AVG, COUNT, MAX, MIN, MIN for OPP)
        4. If week-by-week columns must be included
        5. Whether comparisons (OEM, SubFamily, Hero vs Non-Hero) are required
        6. Whether share, ASP trends, discount elasticity, price-band logic apply
        7. Sorting and limit parameters

        Return ALL logic in JSON format only.

        ======================================================================
        FILTERING LOGIC RULES
        ======================================================================
        ● Text fields (OEM, SubFamily, Processor, Silicon Family, Form Factor):
            operator = "contains"

        ● Numeric fields:
            operators = >, <, >=, <=, ==, !=

        ● Price Bands ("PB by ASP", "PB by MSRP"):
            These are text ranges "700 - 800".
            Lower bound = first number
            Upper bound = second number
            Interpret as:
                "price band > X" → upper_bound > X
                "price band < X" → lower_bound < X
                "between A and B" → lower >= A AND upper <= B
            Encode using operators:
                "range_upper_gt", "range_lower_lt", "range_between"

        ● Hero vs Non-Hero:
            Use exact matching:
                "Hero/NH" = "Hero"
                "Hero/NH" = "Not Hero"


        # VALID WEEKS IN THE DATASET
        VALID_WEEKS = {
            "Jul '26": ["July '26 W1 Vol","July '26 W2 Vol","July '26 W3 Vol",
                        "July '26 W4 Vol","July '26 W5 Vol"],

            "Aug '26": ["Aug '26 W1 Vol","Aug '26 W2 Vol","Aug '26 W3 Vol","Aug '26 W4 Vol"],

            "Sep '26": ["Sept '26 W1 Vol","Sept '26 W2 Vol","Sept '26 W3 Vol","Sept '26 W4 Vol"]
        }


        ======================================================================
        WEEKLY TREND RULES
        ======================================================================
        Weekly columns include:
        - "July '26 W1 ASP", ..., "July '26 W5 Vol"
        - "Aug '26 W1 ASP", ...
        - "Sept '26 W4 Vol"

        If user asks about:
        - trend / week over week
        - decline / spike
        - compare July vs September
        - change across weeks

        → include all relevant weekly columns in target_columns.

        If user asks for "week-over-week change":
        → add a custom aggregation:
            {"function":"custom_diff", "column":"ASP Avg", "alias":"wow_change"}

        ======================================================================
        VOLUME, SHARE, DISCOUNT, ELASTICITY
        ======================================================================
        If question involves:
        - "share", "contribution %"
            → aggregation uses SUM("Total Vol.") and custom share logic

        - "discount elasticity"
            → include discount + ASP + volume columns

        - "total volume"
            → SUM("Total Vol.")

        - "average discount %"
            → AVG("Disc %")

        - "discount > 30%"
            → filtering on "Disc %"

        ======================================================================
        COMPARATIVE LOGIC
        ======================================================================
        If comparing two OEMs, SubFamilies, or Hero vs Non-Hero:
            → use operator="in"

        If comparing trends:
            → include weekly columns for both entities.

        ======================================================================
        OPP (Opening Price Point) SPECIAL RULE
        ======================================================================
        OPP always means the LOWEST ASP.

        Therefore:
        - OPP MUST be represented as:
            {"function": "min", "column": "ASP Avg", "alias": "opp"}

        - NEVER use AVG for OPP
        - NEVER use MAX for OPP

        If user mentions:
        - "OPP"
        - "opening price point"
        - "entry price"
        - "lowest ASP"

        → ALWAYS assign:
            aggregation = [{"function":"min", "column":"ASP Avg", "alias":"opp"}]

        ======================================================================
        RESPONSE FORMAT (valid JSON):
        {{
            "understood_query": "Concise interpretation",
            "target_columns": ["column1", "column2"],
            "filters": [
                {{"column": "column_name", "operator": "...", "value": ...}}
            ],
            "aggregations": [
                {{"function": "sum|avg|min|max|count|custom", "column": "col", "alias": "metric"}}
            ],
            "sort_by": {{"column": "column_name", "ascending": true}},
            "limit": 50,
            "reasoning": "Short explanation"
        }}

        IMPORTANT:
        - If user asks for all rows → filters = []
        - Use exact column names from AVAILABLE COLUMNS
        - Output MUST be valid JSON (NO SQL)
        - Be minimal: include only required columns
        """

        return system_prompt


    
    def _parse_query_with_llm(self, user_query: str, dataframe: pd.DataFrame) -> Dict[str, Any]:
        """
        Use OpenAI to parse user query into structured filters.
        
        Args:
            user_query: Natural language query from user
            dataframe: DataFrame to query
            
        Returns:
            Dictionary with parsed query structure
        """
        self._refresh_token_if_needed()
        
        system_prompt = self._build_system_prompt(dataframe)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"User query: {user_query}"}
                ],
                temperature=0,
                max_tokens=1000
            )
            
            response_text = response.choices[0].message.content
            
            # Extract JSON from response
            import re
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                parsed_response = json.loads(json_match.group())
                return parsed_response
            else:
                raise ValueError("Could not extract JSON from LLM response")
                
        except Exception as e:
            print(f"Error parsing query with LLM: {e}")
            raise
    
    def _apply_filters(self, dataframe: pd.DataFrame, filters: List[Dict]) -> pd.DataFrame:
        """
        Apply filters to DataFrame based on parsed query.
        
        Args:
            dataframe: DataFrame to filter
            filters: List of filter dictionaries
            
        Returns:
            Filtered DataFrame
        """
        result_df = dataframe.copy()
        
        for filter_item in filters:
            column = filter_item.get("column")
            operator = filter_item.get("operator")
            value = filter_item.get("value")
            
            if column not in result_df.columns:
                print(f"Warning: Column '{column}' not found in DataFrame")
                continue
            
            try:
                if operator == "==":
                    result_df = result_df[result_df[column].astype(str).str.lower() == str(value).lower()]
                elif operator == "!=":
                    result_df = result_df[result_df[column].astype(str).str.lower() != str(value).lower()]
                elif operator == ">":
                    result_df = result_df[pd.to_numeric(result_df[column], errors='coerce') > float(value)]
                elif operator == "<":
                    result_df = result_df[pd.to_numeric(result_df[column], errors='coerce') < float(value)]
                elif operator == ">=":
                    result_df = result_df[pd.to_numeric(result_df[column], errors='coerce') >= float(value)]
                elif operator == "<=":
                    result_df = result_df[pd.to_numeric(result_df[column], errors='coerce') <= float(value)]
                elif operator == "contains":
                    result_df = result_df[result_df[column].astype(str).str.lower().str.contains(str(value).lower(), na=False)]
                elif operator == "in":
                    result_df = result_df[result_df[column].isin(value if isinstance(value, list) else [value])]
            except Exception as e:
                print(f"Warning: Error applying filter {filter_item}: {e}")
                continue
        
        return result_df
    
    def retrieve(self, user_query: str, dataframe: pd.DataFrame, return_all_columns: bool = False) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Main retrieval method: parse query and fetch matching rows.
        Supports both SQL-based and JSON-based filtering.
        
        Args:
            user_query: Natural language query from user
            dataframe: DataFrame to query against
            return_all_columns: If True, return all columns; otherwise only requested columns
            
        Returns:
            Tuple of (filtered_dataframe, metadata_dict)
        """
        try:
            if self.use_sql:
                return self._retrieve_with_sql(user_query, dataframe)
            else:
                return self._retrieve_with_json(user_query, dataframe, return_all_columns)
        except Exception as e:
            print(f"❌ Retrieval failed: {e}")
            raise
    
    def _retrieve_with_sql(self, user_query: str, dataframe: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Retrieve data using SQL-based approach.
        
        Args:
            user_query: Natural language query
            dataframe: DataFrame to query
            
        Returns:
            Tuple of (result_dataframe, metadata)
        """
        print(f"\n{'='*80}")
        print(f"📊 SQL-Based Retrieval")
        print(f"{'='*80}")
        print(f"Query: {user_query}\n")
        
        # Generate SQL from natural language
        sql_query = self._generate_sql_query(user_query, dataframe.columns.tolist())
        
        # Execute SQL query
        result_df = self._execute_sql_query(sql_query, dataframe)
        # --------------------------------------------
        # STORE SQL CONTEXT FOR MULTI-TURN MEMORY
        # --------------------------------------------
        import sqlrows

        # 1. Save the full SQL query
        sqlrows.last_sql_query = sql_query

        # 2. Save the aggregated/filtered SQL result
        sqlrows.last_sql_df = result_df.copy()

        # 3. Extract WHERE clause
        match = re.search(
            r"\bWHERE\b(.*?)(?:\bGROUP BY\b|\bORDER BY\b|\bLIMIT\b|$)",
            sql_query,
            flags=re.IGNORECASE | re.DOTALL
        )

        if match:
            where_clause = match.group(1).strip()
        else:
            where_clause = ""

        sqlrows.last_where_clause = where_clause

        # 4. Derive raw rows BEFORE group by
        if where_clause:
            raw_query = f"SELECT * FROM df WHERE {where_clause}"
        else:
            raw_query = "SELECT * FROM df"

        try:
            raw_df = ps.sqldf(raw_query, {"df": dataframe})
        except Exception:
            raw_df = dataframe.copy()

        # 5. Store raw rows
        sqlrows.source_rows_df = raw_df.copy()

        # Prepare metadata
        metadata = {
        "query": user_query,
        "method": "SQL",
        "sql_query": sql_query,
        "rows_returned": len(result_df),
        "total_rows": len(dataframe),
        "returned_percentage": round((len(result_df) / len(dataframe)) * 100, 2),
        "columns_selected": result_df.columns.tolist()
    }

        
        return result_df, metadata
    
    def _retrieve_with_json(self, user_query: str, dataframe: pd.DataFrame, return_all_columns: bool = False) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Retrieve data using JSON-based approach (original method).
        
        Args:
            user_query: Natural language query
            dataframe: DataFrame to query
            return_all_columns: Whether to return all columns
            
        Returns:
            Tuple of (result_dataframe, metadata)
        """
        print(f"\n{'='*80}")
        print(f"🔍 JSON-Based Retrieval")
        print(f"{'='*80}")
        print(f"Query: {user_query}\n")
        
        # Parse query with LLM
        parsed_query = self._parse_query_with_llm(user_query, dataframe)
        print(f"Parsed Query: {json.dumps(parsed_query, indent=2)}")
        
        # Extract components
        target_columns = parsed_query.get("target_columns", dataframe.columns.tolist())
        filters = parsed_query.get("filters", [])
        sort_by = parsed_query.get("sort_by")
        limit = parsed_query.get("limit", 100)
        aggregations = parsed_query.get("aggregations", [])
        
        # Apply filters
        result_df = self._apply_filters(dataframe, filters)
        
        # Select columns
        if not return_all_columns and target_columns:
            available_target_cols = [col for col in target_columns if col in result_df.columns]
            if available_target_cols:
                result_df = result_df[available_target_cols]
        
        # Apply sorting
        if sort_by:
            sort_col = sort_by.get("column")
            ascending = sort_by.get("ascending", True)
            if sort_col in result_df.columns:
                result_df = result_df.sort_values(by=sort_col, ascending=ascending)
        
        # Apply limit
        if limit and limit > 0:
            result_df = result_df.head(limit)
        
        # Prepare metadata
        metadata = {
        "query": user_query,
        "method": "JSON",
        "parsed_query": parsed_query,
        "rows_returned": len(result_df),
        "total_rows": len(dataframe),          # <-- ADD THIS
        "returned_percentage": round((len(result_df) / len(dataframe)) * 100, 2),
        "filters_applied": filters,
        "columns_selected": result_df.columns.tolist(),
        "aggregations": aggregations
    }

        
        return result_df, metadata


if __name__ == "__main__":
    # Load sample data
    df = pd.read_csv("Hero SKU Analysis.csv")
    
    # Initialize retriever
    retriever = DataRetriever()
    
    # Example queries
    queries = [
        "Show me all Dell laptops with at least 16GB memory",
        "Which Hero notebooks have Ryzen processors?",
        "Find all devices priced above $1000 with SSD storage greater than 512GB"
    ]
    
    for query in queries:
        print(f"\n{'='*80}")
        print(f"Query: {query}")
        print('='*80)
        
        try:
            result_df, metadata = retriever.retrieve(query, df)
            print(f"\nFound {metadata['rows_returned']} rows")
            print(result_df)
            print(f"\nMetadata: {json.dumps(metadata, indent=2, default=str)}")
        except Exception as e:
            print(f"Error: {e}")
