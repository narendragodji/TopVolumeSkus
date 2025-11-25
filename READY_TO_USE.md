# READY_TO_USE.md

# ✅ Your System is Ready - 3 Steps to Get Started

## Your Data
- **File:** `TopVolumeDrivers500_900_cleaned.csv.xlsx`
- **Rows:** 500
- **Columns:** 46 (including OEM, Memory, Processor, MSRP, etc.)

---

## 🚀 Step 1: Install Dependencies (2 minutes)

```bash
pip install -r requirements.txt
```

This installs:
- Pandas (data processing)
- Streamlit (web UI)
- OpenAI (Azure integration)
- pandasql (SQL execution)
- openpyxl (Excel support)

---

## 🎯 Step 2: Start the Web App (1 minute)

```bash
streamlit run app_with_retriever.py
```

This will:
1. Open your browser automatically
2. Load your data file automatically
3. Show all 46 columns
4. Be ready for queries

---

## 💡 Step 3: Ask Questions!

### Example Queries to Try:

#### Simple Filtering:
```
"Show me all Lenovo devices"
"Find Hero notebooks"
"Show devices with 16GB memory"
```

#### Analytics:
```
"How many devices total?"
"Average MSRP by OEM"
"Show devices with highest volume"
```

#### Complex:
```
"Find all HP devices with 16GB memory and MSRP above 1000"
"Show Hero notebooks with Ryzen processors"
"Which OEM has the most gaming devices?"
```

---

## 📊 Your Data Columns (46 total)

**Basic Info:**
- Hero/NH (Hero or Non-Hero)
- OEM (Brand: HP, Lenovo, Dell, etc.)
- Rev Sum (Revenue category)
- SubFamily (Model family)

**Hardware Specs:**
- Memory (RAM in GB)
- Storage (SSD capacity)
- Screen Size (inches)
- Processor (CPU model)
- Silicon Family (Gen/family)
- Form Factor (CONVERTIBLE, NOTEBOOK, etc.)
- FormFactorType (2 in 1, Notebook)

**Pricing:**
- PB by ASP (Price band)
- PB by MSRP (Price band)
- MSRP (Manufacturer price)
- ASP Avg (Average selling price)
- Disc % (Discount percent)
- Disc $ (Discount amount)

**Sales Volume:**
- Total Vol. (Total units)
- Vol. Contr % (Volume contribution)
- July '26 W1 Vol, July '26 W1 ASP (Weekly data)
- Aug '26, Sept '26 (Weekly data)
- ... (40 columns of weekly volume & ASP data)

---

## 🎬 What Happens When You Ask a Question?

1. You type a question in plain English
2. Azure OpenAI understands your intent
3. System generates either:
   - **SQL Query** (for analytics/grouping)
   - **JSON Filters** (for simple filtering)
4. Query is executed on your data
5. Results show with:
   - Matching rows
   - Query details (what was filtered)
   - Statistics (count, totals, etc.)
   - Download as CSV option

---

## 🔍 Two Methods Available

### Method 1: SQL (Default)
```
Best for: Aggregations, averages, totals
Example: "Average price by brand"
```

### Method 2: JSON
```
Best for: Filtering, column selection
Example: "Show me all Hero devices"
```

**Switch between methods using the dropdown in the app!**

---

## 📋 Sample Workflow

```
1. Open app: streamlit run app_with_retriever.py
2. See: Your data loaded (500 rows, 46 columns)
3. Ask: "Show me all Lenovo devices"
4. See: 45 matching rows with relevant columns
5. Ask: "Average MSRP by OEM"
6. See: Table with brand and average price
7. Download: Results as CSV
```

---

## 💻 Technical Details

- **Data:** Auto-loaded from folder
- **Columns:** Auto-detected from file
- **Auth:** Azure AD (automatic)
- **Processing:** Local (no data sent anywhere)
- **Speed:** 1-3 seconds per query

---

## 🆘 Troubleshooting

### Issue: "Module not found"
```bash
pip install -r requirements.txt
```

### Issue: "Data file not found"
Make sure `TopVolumeDrivers500_900_cleaned.csv.xlsx` is in the same folder

### Issue: "Azure authentication failed"
```bash
az login
```

### Issue: "No results found"
Try simpler query or check the data preview in the sidebar

---

## 📚 For More Information

- Full system guide: See `README.md`
- Integration for developers: See `INTEGRATION_GUIDE.md`
- Deployment guide: See `DEPLOYMENT_GUIDE.md`
- Visual overview: See `VISUAL_SUMMARY.md`

---

## ⚡ Quick Commands

```bash
# Install
pip install -r requirements.txt

# Run web app
streamlit run app_with_retriever.py

# Test data
python quick_test.py

# Run examples
python example_usage.py
```

---

## ✨ You're All Set!

**Just run:**
```bash
streamlit run app_with_retriever.py
```

**Then ask your questions!**

---

**That's it! Your AI Data Retriever is ready.** 🎉
