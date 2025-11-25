# README.md

# 🤖 AI-Powered Data Retriever with Azure OpenAI

A sophisticated data retrieval system that uses Azure OpenAI to understand natural language queries and fetch relevant rows from your dataset.

## 📋 Overview

This project consists of multiple components working together:

### Core Components

1. **`token_manager.py`** - Azure AD Token Management
   - Thread-safe singleton for token management
   - Automatic token refresh before expiration
   - Provides secure authentication for Azure OpenAI

2. **`context.py`** - Data Dictionary
   - Comprehensive descriptions of all dataset columns
   - Real-world examples for each column
   - Helps AI understand your data structure

3. **`data_retriever.py`** - Main Retriever Engine
   - Parses natural language queries using OpenAI
   - Converts queries into structured filters
   - Applies filters and returns matching rows
   - Provides detailed metadata about each query

4. **`app_with_retriever.py`** - Streamlit Web Interface
   - User-friendly web application
   - Query history tracking
   - Results visualization and export
   - Query analysis and statistics

## 🚀 Getting Started

### Prerequisites

```bash
pip install streamlit pandas openai azure-identity
```

### Installation

1. Clone or download the project files to your workspace
2. Ensure all files are in the same directory
3. Set up Azure credentials (see Authentication section)

### Authentication

The system uses **Azure AD (Managed Identity)** for authentication:

```python
from token_manager import TokenManager

# Automatically handles token refresh
token_manager = TokenManager()
token = token_manager.get_token()
```

### Usage

#### Option 1: Web Interface (Recommended)

```bash
streamlit run app_with_retriever.py
```

Then:
1. Upload your CSV file
2. Enter your natural language question
3. View results with detailed analysis

#### Option 2: Direct Python Usage

```python
from data_retriever import DataRetriever
import pandas as pd

# Load your data
df = pd.read_csv("your_file.csv")

# Initialize retriever
retriever = DataRetriever()

# Execute query
query = "Show me all Dell laptops with 16GB memory"
result_df, metadata = retriever.retrieve(query, df)

print(f"Found {metadata['rows_returned']} rows")
print(result_df)
```

## 📊 Query Examples

### Example 1: Brand and Specs
```
Show me all Dell laptops with at least 16GB memory
```

### Example 2: Category Filter
```
Which Hero notebooks have Ryzen processors?
```

### Example 3: Price Range
```
Find all gaming devices priced above $1000
```

### Example 4: Multiple Conditions
```
Show me non-hero Lenovo devices with 512GB storage and MSRP between $800 and $1200
```

## 🏗️ Architecture

```
┌─────────────────────────────────────────┐
│     User Query (Natural Language)       │
└──────────────────┬──────────────────────┘
                   │
                   ▼
        ┌──────────────────────────┐
        │   OpenAI GPT-4 Turbo    │
        │   (Query Parser)        │
        │                         │
        │  - Understands intent   │
        │  - Extracts conditions  │
        │  - Generates JSON spec  │
        └──────────────┬──────────┘
                       │
                       ▼
        ┌──────────────────────────┐
        │   Filter Engine          │
        │   - Apply filters        │
        │   - Select columns       │
        │   - Sort results         │
        │   - Aggregate data       │
        └──────────────┬──────────┘
                       │
                       ▼
        ┌──────────────────────────┐
        │   Filtered DataFrame     │
        │   + Metadata             │
        └──────────────┬──────────┘
                       │
                       ▼
   ┌────────────────────────────────────┐
   │  Streamlit UI / Direct Python      │
   │  - Display results                 │
   │  - Export to CSV                   │
   │  - Show statistics                 │
   └────────────────────────────────────┘
```

## 🔑 Key Features

### Intelligent Query Parsing
- Understands complex natural language requests
- Interprets domain-specific terms (e.g., "expensive" → high price)
- Handles multiple conditions and logical operations

### Flexible Filtering
- Support for: `==`, `!=`, `>`, `<`, `>=`, `<=`, `contains`, `in`
- Case-insensitive text matching
- Numeric comparison handling

### Data Dictionary Integration
- AI references column descriptions from `context.py`
- Understands real-world examples
- Improves accuracy of query interpretation

### Secure Authentication
- Thread-safe token management
- Automatic token refresh
- Azure AD integration

### Results Metadata
- Detailed query analysis
- Filter documentation
- Execution statistics

## 🛠️ Configuration

### Update Azure Endpoint

Edit `data_retriever.py`:

```python
self.client = AzureOpenAI(
    azure_endpoint="YOUR_AZURE_ENDPOINT",  # Replace this
    azure_ad_token=self.token_manager.get_token(),
    api_version="2024-12-01-preview"
)
```

### Update Model Name

```python
self.model = "YOUR_MODEL_DEPLOYMENT"  # e.g., "gpt-4-turbo"
```

## 📈 Advanced Features

### Aggregations
The retriever supports aggregations:
```json
{
    "aggregations": [
        {"function": "sum", "column": "Total Vol.", "alias": "total_volume"},
        {"function": "avg", "column": "MSRP", "alias": "avg_price"}
    ]
}
```

### Sorting
```json
{
    "sort_by": {
        "column": "MSRP",
        "ascending": false
    }
}
```

### Result Limiting
```json
{
    "limit": 50
}
```

## 🐛 Troubleshooting

### Token Expiration
```
Error: Invalid authentication token
```
**Solution:** Token automatically refreshes. Ensure Azure credentials are configured.

### Column Not Found
```
Warning: Column 'ColumnName' not found
```
**Solution:** Check exact column names in your CSV. Update `context.py` if needed.

### Query Parser Issues
```
Error: Could not extract JSON from LLM response
```
**Solution:** Try rephrasing your question or use more specific column names.

## 📝 Project Structure

```
CDF/
├── token_manager.py          # Azure AD token management
├── context.py                # Data dictionary
├── data_retriever.py         # Main retrieval engine
├── app_with_retriever.py     # Streamlit web interface
├── Chatbot.py                # Original chatbot (reference)
└── README.md                 # This file
```

## 🔐 Security

- **Token Management:** Automatic refresh, thread-safe singleton
- **Data Privacy:** No data storage, processed in-memory only
- **Authentication:** Azure AD integration
- **API Calls:** Only filtered queries sent to OpenAI

## 📚 Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| pandas | Latest | Data manipulation |
| streamlit | Latest | Web UI |
| openai | Latest | Azure OpenAI client |
| azure-identity | Latest | Azure authentication |

## 🤝 Contributing

To extend this system:

1. **Add custom operators** in `DataRetriever._apply_filters()`
2. **Enhance system prompt** in `_build_system_prompt()`
3. **Add aggregation functions** for statistical queries
4. **Create custom visualizations** in the Streamlit app

## 📄 License

This project is proprietary to Mu Sigma Business Solutions Pvt. Ltd.

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review Azure OpenAI documentation
3. Verify Azure credentials and endpoint configuration

---

**Version:** 1.0  
**Last Updated:** November 2025
