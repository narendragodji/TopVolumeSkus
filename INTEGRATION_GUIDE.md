# INTEGRATION_GUIDE.md

# 🔗 Integration Guide: SQL + JSON Retrieval System

## Overview

Your system now supports **two powerful retrieval methods**:

1. **SQL-Based Retrieval** (from `filtering.py`)
   - Direct SQL query generation using pandasql
   - Best for aggregations, comparisons, and complex logic
   - Native SQL capabilities: GROUP BY, ORDER BY, JOINs

2. **JSON-Based Retrieval** (original DataRetriever)
   - Structured filter parsing approach
   - Best for filtering and column selection
   - More explainable and controllable

## Files Structure

```
CDF/
├── token_manager.py              # Azure AD authentication (shared)
├── context.py                    # Data dictionary (shared)
├── filtering.py                  # SQL generation functions
├── data_retriever.py             # Unified retriever (SQL + JSON)
├── app_with_retriever.py         # Streamlit web UI (supports both)
├── example_usage.py              # Interactive examples (both methods)
└── README.md                     # Main documentation
```

## How to Use

### Option 1: SQL-Based Retrieval (Recommended for Complex Queries)

```python
from data_retriever import DataRetriever
import pandas as pd

# Load data
df = pd.read_csv("Hero SKU Analysis.csv")

# Create SQL-based retriever
retriever = DataRetriever(use_sql=True)

# Execute query
query = "Show me all Dell laptops with 16GB memory"
result_df, metadata = retriever.retrieve(query, df)

print(f"Rows: {metadata['rows_returned']}")
print(f"SQL Query: {metadata['sql_query']}")
print(result_df)
```

### Option 2: JSON-Based Retrieval (Recommended for Simple Queries)

```python
from data_retriever import DataRetriever
import pandas as pd

# Load data
df = pd.read_csv("Hero SKU Analysis.csv")

# Create JSON-based retriever
retriever = DataRetriever(use_sql=False)

# Execute query
query = "Show me all Dell laptops with 16GB memory"
result_df, metadata = retriever.retrieve(query, df)

print(f"Rows: {metadata['rows_returned']}")
print(f"Filters: {metadata['filters_applied']}")
print(result_df)
```

### Option 3: Web UI (Both Methods Available)

```bash
streamlit run app_with_retriever.py
```

Then select your preferred method from the dropdown!

## Method Comparison

| Feature | SQL-Based | JSON-Based |
|---------|-----------|-----------|
| Aggregations (SUM, AVG) | ✅ Yes | ❌ No |
| GROUP BY | ✅ Yes | ❌ No |
| ORDER BY | ✅ Yes | ✅ Basic |
| Complex Conditions | ✅ Yes | ✅ Limited |
| Explainability | ⚠️ Medium | ✅ High |
| Performance | ✅ Fast | ✅ Fast |
| SQL Visibility | ✅ Yes | ❌ No |
| Learning Curve | ⚠️ Medium | ✅ Low |

## Example Queries

### SQL-Based (Aggregations)
```
Query: "How many Hero devices does Dell have?"
Result: Single row with COUNT(*) value

Query: "Show average MSRP by OEM"
Result: Table with OEM and AVG(MSRP) columns
```

### JSON-Based (Filtering)
```
Query: "Show me all Dell Hero devices"
Result: All matching rows with relevant columns

Query: "Find devices with 16GB memory"
Result: Filtered table with memory = 16GB
```

## Configuration

### Model Names
Edit `data_retriever.py`:
```python
self.model = "Brick"  # SQL generation model (from filtering.py)
self.gpt_model = "gpt-4-turbo"  # JSON filtering model
```

### Azure Endpoint
Update in `data_retriever.py`:
```python
self.client = AzureOpenAI(
    azure_endpoint="https://fordmustang.openai.azure.com/",  # Your endpoint
    azure_ad_token=token,
    api_version="2024-12-01-preview"
)
```

## API Reference

### DataRetriever Class

#### Initialization
```python
retriever = DataRetriever(use_sql=True)
```
- `use_sql` (bool): If True, use SQL-based filtering; if False, use JSON-based

#### Main Method
```python
result_df, metadata = retriever.retrieve(
    user_query: str,
    dataframe: pd.DataFrame,
    return_all_columns: bool = False
)
```

**Returns:**
- `result_df` (pd.DataFrame): Filtered results
- `metadata` (dict): Contains:
  - `query`: Original query
  - `method`: "SQL" or "JSON"
  - `sql_query` (SQL only): Generated SQL
  - `parsed_query` (JSON only): Parsed structure
  - `rows_returned`: Number of results
  - `columns_selected`: Selected columns

## Advanced Usage

### Switching Methods Mid-Session

```python
sql_retriever = DataRetriever(use_sql=True)
json_retriever = DataRetriever(use_sql=False)

# Try SQL first
try:
    result_df, metadata = sql_retriever.retrieve(query, df)
except Exception as e:
    print(f"SQL failed: {e}")
    # Fallback to JSON
    result_df, metadata = json_retriever.retrieve(query, df)
```

### Custom Processing

```python
result_df, metadata = retriever.retrieve(query, df)

# Additional processing
if metadata['method'] == 'SQL':
    print(f"SQL Query: {metadata['sql_query']}")
else:
    print(f"Filters: {metadata['filters_applied']}")

# Apply additional filters
result_df = result_df[result_df['MSRP'] > 1000]
```

### Batch Queries

```python
queries = [
    "Show me all Dell products",
    "How many Hero devices?",
    "Find Lenovo devices with 16GB memory"
]

retriever = DataRetriever(use_sql=True)

for query in queries:
    result_df, metadata = retriever.retrieve(query, df)
    print(f"\n{query}")
    print(f"Results: {metadata['rows_returned']} rows")
    print(result_df.head())
```

## Troubleshooting

### Token Issues
```
Error: Invalid authentication token
```
**Solution:** Token automatically refreshes via `TokenManager`. Ensure Azure credentials are configured.

### SQL Syntax Errors
```
Error: The generated SQL query failed: ...
```
**Solution:** 
- Try rephrasing your question
- Ensure column names match exactly (check `context.py`)
- Use more specific terminology

### JSON Filtering Issues
```
Warning: Column 'ColumnName' not found in DataFrame
```
**Solution:**
- Check exact column names in your CSV
- Update `context.py` if columns changed
- Use column names from the data dictionary

### Model Not Found
```
Error: Model 'Brick' not found
```
**Solution:**
- Verify model deployment name in Azure OpenAI
- Update `self.model` in `data_retriever.py` with correct name

## Performance Tips

1. **For Aggregations:** Use SQL-based method
   - Native SQL optimization
   - Direct GROUP BY support
   - Faster for large datasets

2. **For Filtering:** Use JSON-based method
   - Simpler parsing logic
   - More predictable behavior
   - Good for interactive use

3. **For Unknown Queries:** Use SQL method
   - More flexible natural language handling
   - Better at interpretation
   - Fallback to JSON if SQL fails

## Testing

Run the example script:
```bash
python example_usage.py
```

This will:
1. Load your CSV file
2. Test both SQL and JSON methods
3. Show success/failure rates
4. Provide interactive testing mode

## Extending the System

### Add Custom Operators (JSON Method)

Edit `DataRetriever._apply_filters()`:
```python
elif operator == "between":
    result_df = result_df[
        (result_df[column] >= value[0]) & 
        (result_df[column] <= value[1])
    ]
```

### Add SQL Hints

Edit `_build_sql_context_prompt()` to add domain-specific guidance for better SQL generation.

### Add Result Processing

```python
result_df, metadata = retriever.retrieve(query, df)

# Add custom post-processing
if metadata['method'] == 'SQL':
    # SQL-specific processing
    result_df = result_df.round(2)
else:
    # JSON-specific processing
    result_df = result_df.sort_index()
```

## Integration with Your Existing Code

The system integrates seamlessly with:
- `filtering.py` - SQL generation logic
- `token_manager.py` - Authentication
- `context.py` - Data dictionary
- Your existing Streamlit app

No changes needed to existing files - they work as-is!

## Migration Path

If you're switching from pure `filtering.py`:

**Before:**
```python
from filtering import get_sql_from_llm, filter_data_from_question

result_df = filter_data_from_question("Your query", df)
```

**After:**
```python
from data_retriever import DataRetriever

retriever = DataRetriever(use_sql=True)
result_df, metadata = retriever.retrieve("Your query", df)
```

## Support & Debugging

Enable debug logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)

retriever = DataRetriever(use_sql=True)
result_df, metadata = retriever.retrieve(query, df)
```

Check metadata for insights:
```python
print(json.dumps(metadata, indent=2, default=str))
```

---

**Version:** 1.0  
**Last Updated:** November 2025  
**Status:** Production Ready
