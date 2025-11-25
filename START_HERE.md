# START_HERE.md

# 🎯 START HERE - Welcome to Your AI Data Retriever!

## What You Have

You now have a **complete AI-powered data retrieval system** that lets users ask questions in plain English and get instant answers from your data.

```
User Question:  "Show me all Dell laptops with 16GB memory"
        ↓
    AI Processing (Azure OpenAI)
        ↓
    Smart Query Generation
        ↓
    Data Retrieval
        ↓
    Results: [Matching devices] + [Metadata]
```

---

## 🚀 Get Started in 3 Steps

### Step 1: Install (2 minutes)
```bash
pip install -r requirements.txt
```

### Step 2: Choose Your Interface

#### 🌐 Web Interface (Easiest)
```bash
streamlit run app_with_retriever.py
```
- Upload your CSV
- Ask questions via web UI
- See results instantly
- Download as CSV

#### 🖥️ Command Line (Quick Test)
```bash
python example_usage.py
```
- Test both SQL and JSON methods
- See example queries
- Try your own queries

#### 🐍 Python Script (Integration)
```python
from data_retriever import DataRetriever
import pandas as pd

df = pd.read_csv("your_file.csv")
retriever = DataRetriever(use_sql=True)
result, metadata = retriever.retrieve("Your question", df)
print(result)
```

### Step 3: Ask Questions!

**Simple Questions:**
- "Show me all Dell devices"
- "Which products are Hero models?"

**Complex Questions:**
- "How many Hero notebooks per brand?"
- "What's the average price by OEM?"
- "Find all devices with 16GB memory and 512GB storage"

---

## 📊 Two Powerful Methods

### 🔍 JSON Method
**Good for:** Simple filtering  
**Example:** "Show me all Dell Hero devices with 16GB memory"  
**Pros:** Easy to understand, transparent  
**Use when:** You want filtering and column selection

### 📈 SQL Method
**Good for:** Complex analysis  
**Example:** "Show average price per brand"  
**Pros:** Powerful, supports GROUP BY, ORDER BY  
**Use when:** You need aggregations or complex logic

---

## 📚 Documentation Quick Links

| I want to... | Read this |
|--------------|-----------|
| Get started quickly | [QUICK_START.md](QUICK_START.md) |
| Learn all details | [README.md](README.md) |
| Integrate into code | [INTEGRATION_GUIDE.md](INTEGRATION_GUIDE.md) |
| Deploy to production | [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) |
| Understand architecture | [SYSTEM_SUMMARY.md](SYSTEM_SUMMARY.md) |
| Find a file | [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md) |
| Browse all docs | [INDEX.md](INDEX.md) |

---

## 💡 Common Use Cases

### For Business Users
```bash
streamlit run app_with_retriever.py
# Upload your CSV → Ask questions → Get answers
```

### For Data Analysts
```python
# Use SQL method for aggregations
retriever = DataRetriever(use_sql=True)
result = retriever.retrieve("Total volume by brand", df)
```

### For Developers
```python
# Integrate into your application
from data_retriever import DataRetriever

retriever = DataRetriever(use_sql=False)
result, metadata = retriever.retrieve(query, df)
```

---

## ✨ What Makes This Special

### 🤖 AI-Powered
- Understands natural language
- No SQL knowledge needed
- Intelligent query interpretation

### 🔐 Secure
- Azure AD authentication
- Automatic token refresh
- No data storage

### 📚 Smart
- Uses your data dictionary
- Understands column meanings
- Maps business terms to data

### ⚡ Fast
- Direct database operations
- Efficient filtering
- Sub-second responses

### 📊 Flexible
- SQL or JSON methods
- Web UI or Python API
- Multiple deployment options

---

## 🎓 Learning by Example

### Example 1: Simple Query (JSON)
```python
from data_retriever import DataRetriever
import pandas as pd

df = pd.read_csv("Hero SKU Analysis.csv")
retriever = DataRetriever(use_sql=False)  # JSON method

result, metadata = retriever.retrieve(
    "Show me all Dell devices",
    df
)

print(result)
# Output: DataFrame with all Dell rows
```

### Example 2: Aggregation (SQL)
```python
from data_retriever import DataRetriever
import pandas as pd

df = pd.read_csv("Hero SKU Analysis.csv")
retriever = DataRetriever(use_sql=True)   # SQL method

result, metadata = retriever.retrieve(
    "Show average MSRP by OEM",
    df
)

print(result)
# Output: DataFrame with OEM and avg_price columns
```

### Example 3: Web Interface
```bash
streamlit run app_with_retriever.py
# 1. Launches web browser to http://localhost:8501
# 2. Upload CSV file
# 3. Enter query: "How many Hero devices?"
# 4. See results with statistics
```

---

## 🗂️ File Structure

### New Files (Ready to Use)
```
data_retriever.py          ← Main retriever (435 lines)
app_with_retriever.py      ← Web interface (300+ lines)
example_usage.py           ← Examples (200+ lines)
requirements.txt           ← Dependencies
[8 documentation files]    ← Complete guides
```

### Existing Files (Already Integrated)
```
token_manager.py           ← Azure auth (no changes)
context.py                 ← Data dict (no changes)
filtering.py               ← SQL functions (no changes)
```

---

## ✅ Checklist

- [ ] Read this file (5 min)
- [ ] Install dependencies: `pip install -r requirements.txt`
- [ ] Run example: `python example_usage.py`
- [ ] Start web UI: `streamlit run app_with_retriever.py`
- [ ] Upload your CSV file
- [ ] Ask a test question
- [ ] Check the results
- [ ] Read [INTEGRATION_GUIDE.md](INTEGRATION_GUIDE.md) for advanced use

---

## 🆘 Quick Troubleshooting

### Issue: "Module not found"
```bash
pip install -r requirements.txt
```

### Issue: "Authentication failed"
```bash
az login
# or set environment variables (see DEPLOYMENT_GUIDE.md)
```

### Issue: "Column not found"
- Check column names in `context.py`
- Use exact column names from your CSV

### Issue: "No results"
- Try simpler query
- Check if data contains matching values
- Use JSON method to debug

---

## 🎯 Next Steps

### Right Now (5 minutes)
```bash
python example_usage.py
```

### In 10 Minutes
```bash
streamlit run app_with_retriever.py
```

### In 30 Minutes
- Read [INTEGRATION_GUIDE.md](INTEGRATION_GUIDE.md)
- Integrate into your code
- Test with your data

### In 2 Hours
- Read [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)
- Deploy to your environment

---

## 💬 Example Queries to Try

### JSON Method (Simple Filtering)
```
"Show me all Dell devices"
"Find Hero notebooks"
"Show devices with 16GB memory"
"List products with Ryzen processors"
```

### SQL Method (Analytics)
```
"How many devices total?"
"Average price by brand"
"Count of Hero devices per OEM"
"Total volume of Dell products"
```

---

## 🔑 Key Concepts

### Query
What the user types in English

### Method
- SQL: For aggregations and complex logic
- JSON: For filtering and column selection

### Metadata
Information about how the query was processed
- Number of rows
- Filters applied
- SQL query used
- Processing method

### Token
Authentication credential (refreshes automatically)

---

## 📊 System Architecture

```
┌─────────────────────────────────┐
│   User Natural Language Query   │
└────────────────┬────────────────┘
                 │
      ┌──────────┴──────────┐
      │                     │
  ┌───▼────┐        ┌──────▼─────┐
  │ SQL    │        │ JSON       │
  │ Method │        │ Method     │
  └───┬────┘        └──────┬─────┘
      │                     │
      └──────────┬──────────┘
                 │
       ┌─────────▼──────────┐
       │ Filtered DataFrame │
       │ + Metadata         │
       └────────────────────┘
```

---

## 🏆 What You Can Do Now

✅ Ask questions in English  
✅ Get instant data retrieval  
✅ No SQL knowledge needed  
✅ Choose SQL or JSON method  
✅ Use web UI or Python API  
✅ Export results as CSV  
✅ View data statistics  
✅ See query metadata  

---

## 🎓 Learn More

### Quick Learners
→ Jump to [QUICK_START.md](QUICK_START.md)

### Developers
→ Jump to [INTEGRATION_GUIDE.md](INTEGRATION_GUIDE.md)

### DevOps / Deployment
→ Jump to [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)

### Everyone
→ Browse [INDEX.md](INDEX.md) for all docs

---

## 🚀 Ready to Launch?

### Option A: Web Interface (Recommended for First-Time Users)
```bash
streamlit run app_with_retriever.py
```

### Option B: Quick Test (Recommended for Developers)
```bash
python example_usage.py
```

### Option C: Python Integration (Recommended for Integration)
```python
from data_retriever import DataRetriever
# See INTEGRATION_GUIDE.md for details
```

---

## 💬 What to Ask

### Good Questions (Try These!)
```
"Show me all Dell devices"
"How many Hero notebooks?"
"Find devices with 16GB memory"
"Average price by brand"
"Devices with Core i7 processors"
```

### Tips
- Be specific: "Dell" not "brand"
- Use column names: "MSRP" not "price"
- Ask naturally: AI understands context
- More details = better results

---

## 📞 Quick Help

| Need Help With | See |
|---|---|
| Installation | [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md#installation-steps) |
| First query | [QUICK_START.md](QUICK_START.md#5-minute-start) |
| Integration | [INTEGRATION_GUIDE.md](INTEGRATION_GUIDE.md) |
| Troubleshooting | [README.md](README.md#troubleshooting) |
| Architecture | [SYSTEM_SUMMARY.md](SYSTEM_SUMMARY.md) |

---

## 🎉 You're All Set!

Everything you need is ready:
- ✅ Code (data_retriever.py)
- ✅ UI (app_with_retriever.py)  
- ✅ Examples (example_usage.py)
- ✅ Documentation (8 guides)
- ✅ Dependencies (requirements.txt)

**Start here:** `streamlit run app_with_retriever.py`

---

**Made with ❤️ for data lovers**

**Questions?** Check [INDEX.md](INDEX.md)  
**Ready to go?** Run `pip install -r requirements.txt`  
**Let's query!** 🚀
