# QUICK_START.md

# 🚀 Quick Start Guide

## Installation

### Step 1: Install Dependencies
```bash
pip install pandas openai azure-identity pandasql streamlit
```

### Step 2: Verify Files
Ensure these files exist in your CDF folder:
- `token_manager.py` ✅
- `context.py` ✅
- `filtering.py` ✅
- `data_retriever.py` ✅
- `app_with_retriever.py` ✅
- `example_usage.py` ✅

### Step 3: Configure Azure
Your system uses `DefaultAzureCredential()` - ensure:
```bash
# On Windows with Azure CLI
az login

# Or set environment variables
export AZURE_CLIENT_ID=<your_client_id>
export AZURE_CLIENT_SECRET=<your_secret>
export AZURE_TENANT_ID=<your_tenant>
```

## 5-Minute Start

### Method 1: Command Line
```bash
python example_usage.py
```
- Tests both SQL and JSON methods
- Shows example queries
- Interactive query mode

### Method 2: Web Interface
```bash
streamlit run app_with_retriever.py
```
- Upload your CSV
- Choose SQL or JSON method
- See results in real-time

### Method 3: Python Script
```python
from data_retriever import DataRetriever
import pandas as pd

# Load data
df = pd.read_csv("your_file.csv")

# Create retriever (SQL method)
retriever = DataRetriever(use_sql=True)

# Ask a question
result, metadata = retriever.retrieve("Show me all Dell devices", df)

# View results
print(result)
```

## Choose Your Method

### 🔍 JSON Method (use_sql=False)
**When:** You want simple filtering
```python
retriever = DataRetriever(use_sql=False)
result, metadata = retriever.retrieve(
    "Show me all laptops with 16GB memory",
    df
)
```

**Best for:**
- Simple filtering: "Show me Dell laptops"
- Column selection: "Show me name and price"
- Basic sorting: "Order by price"

### 📊 SQL Method (use_sql=True)
**When:** You need aggregations or complex logic
```python
retriever = DataRetriever(use_sql=True)
result, metadata = retriever.retrieve(
    "How many Hero devices per brand?",
    df
)
```

**Best for:**
- Aggregations: "Average price of Dell devices"
- Counting: "How many devices total?"
- Grouping: "Results grouped by brand"
- Complex conditions: "Devices with A and (B or C)"

## Common Queries

### Simple Filtering
```
"Show me all Dell laptops"
"Find devices with 16GB memory"
```
→ Use **JSON Method**

### Aggregations
```
"How many devices total?"
"Average price by brand"
"Total volume per category"
```
→ Use **SQL Method**

### Complex Analysis
```
"Compare Dell vs Lenovo pricing"
"Show devices per brand with average MSRP"
"Which brands have the most Hero devices?"
```
→ Use **SQL Method**

## Example Queries

### SQL Examples
```sql
"Show the average MSRP of Hero notebooks by OEM"
"How many devices does each brand have?"
"What's the total volume sold for Dell Hero products?"
```

### JSON Examples
```json
"Show me all Dell Hero devices with 16GB RAM"
"Find Lenovo notebooks with Ryzen processors"
"List devices with storage greater than 512GB"
```

## View Results

```python
result_df, metadata = retriever.retrieve(query, df)

# View data
print(result_df)

# View metadata
print(f"Rows found: {metadata['rows_returned']}")
print(f"Method used: {metadata['method']}")

# SQL-specific
if metadata['method'] == 'SQL':
    print(f"SQL Query:\n{metadata['sql_query']}")

# JSON-specific
if metadata['method'] == 'JSON':
    print(f"Filters: {metadata['filters_applied']}")
```

## Download Results

### From Web UI
- Click "Download Results as CSV" button

### From Python
```python
result_df.to_csv("results.csv", index=False)
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| `FileNotFoundError` | Place CSV in same folder as script |
| `Token expired` | Runs automatically, no action needed |
| `Column not found` | Check exact column name in `context.py` |
| `SQL syntax error` | Try rephrasing your question |
| `No results` | Try fewer conditions in your query |

## Data Dictionary Reference

Your data has these main columns:
- **OEM**: Brand (Dell, HP, Lenovo, etc.)
- **Hero/NH**: Hero or Non-Hero model
- **Memory**: RAM in GB (8, 16, 32, etc.)
- **Storage**: SSD capacity (512, 1000, etc.)
- **Processor**: CPU model (Core i7, Ryzen 7, etc.)
- **Silicon Family**: Gen/family (Raptor Lake, etc.)
- **Screen Size**: Display size (14", 15.6", 16")
- **MSRP**: Price in USD
- **Total Vol.**: Units sold
- **PB by MSRP**: Price band

## Advanced Tips

### Chain Queries
```python
# Query 1: Get all Dell devices
result1, _ = retriever.retrieve("Show all Dell devices", df)

# Query 2: Filter from query 1
result2, _ = retriever.retrieve("Hero devices with 16GB", result1)
```

### Try Both Methods
```python
sql_retriever = DataRetriever(use_sql=True)
json_retriever = DataRetriever(use_sql=False)

# Try SQL first (for complex queries)
try:
    result, metadata = sql_retriever.retrieve(query, df)
except:
    # Fallback to JSON
    result, metadata = json_retriever.retrieve(query, df)
```

### Export with Metadata
```python
result_df, metadata = retriever.retrieve(query, df)

# Save both data and metadata
result_df.to_csv("data.csv")
with open("metadata.json", "w") as f:
    json.dump(metadata, f, indent=2, default=str)
```

## Next Steps

1. **Try the examples:** `python example_usage.py`
2. **Use the web UI:** `streamlit run app_with_retriever.py`
3. **Read full docs:** See `INTEGRATION_GUIDE.md`
4. **Integrate with your code:** Use `DataRetriever` class

## Support

- Check `README.md` for full documentation
- See `INTEGRATION_GUIDE.md` for advanced usage
- Review `example_usage.py` for code samples
- Check `context.py` for data dictionary

---

**Ready to go!** Start with:
```bash
python example_usage.py
```
