# DEPLOYMENT_GUIDE.md

# 🚀 Deployment Guide

## Pre-Deployment Checklist

- [ ] All Python files present and correct
- [ ] Azure OpenAI endpoint configured
- [ ] Azure credentials set up (Az CLI or environment variables)
- [ ] CSV data file accessible
- [ ] Python 3.8+ installed
- [ ] Virtual environment created (recommended)

## Installation Steps

### Step 1: Create Virtual Environment

#### Windows (PowerShell)
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

#### Windows (CMD)
```cmd
python -m venv venv
venv\Scripts\activate.bat
```

#### macOS/Linux
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

Or install individually:
```bash
pip install pandas openai azure-identity pandasql streamlit
```

### Step 3: Configure Azure Credentials

#### Option A: Azure CLI (Recommended)
```bash
az login
```
This automatically sets up credentials for the system.

#### Option B: Environment Variables
```bash
# Windows PowerShell
$env:AZURE_CLIENT_ID = "your_client_id"
$env:AZURE_CLIENT_SECRET = "your_secret"
$env:AZURE_TENANT_ID = "your_tenant_id"

# Windows CMD
set AZURE_CLIENT_ID=your_client_id
set AZURE_CLIENT_SECRET=your_secret
set AZURE_TENANT_ID=your_tenant_id

# Linux/macOS
export AZURE_CLIENT_ID="your_client_id"
export AZURE_CLIENT_SECRET="your_secret"
export AZURE_TENANT_ID="your_tenant_id"
```

#### Option C: .env File
Create `.env` file in your project root:
```
AZURE_CLIENT_ID=your_client_id
AZURE_CLIENT_SECRET=your_secret
AZURE_TENANT_ID=your_tenant_id
AZURE_ENDPOINT=https://fordmustang.openai.azure.com/
```

Then load in your code:
```python
from dotenv import load_dotenv
load_dotenv()
```

### Step 4: Verify Installation

```bash
python -c "from data_retriever import DataRetriever; print('✅ Installation successful')"
```

## Deployment Options

### Option 1: Local Development

```bash
# Terminal 1: Start Streamlit App
streamlit run app_with_retriever.py

# Terminal 2: Run Examples
python example_usage.py
```

**Access:** http://localhost:8501

### Option 2: Streamlit Cloud

1. Push code to GitHub
2. Connect to Streamlit Cloud
3. Add secrets in Streamlit Cloud:
   ```
   AZURE_CLIENT_ID = "..."
   AZURE_CLIENT_SECRET = "..."
   AZURE_TENANT_ID = "..."
   ```
4. Deploy

### Option 3: Docker Deployment

#### Create Dockerfile
```dockerfile
FROM python:3.10-slim

WORKDIR /app

# Copy requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Create .streamlit config
RUN mkdir -p ~/.streamlit && \
    echo "[server]\nheadless = true\nport = 8501\nenableXsrfProtection = false" > ~/.streamlit/config.toml

# Expose port
EXPOSE 8501

# Run Streamlit
CMD ["streamlit", "run", "app_with_retriever.py"]
```

#### Build and Run
```bash
# Build image
docker build -t ai-retriever .

# Run container
docker run -p 8501:8501 \
  -e AZURE_CLIENT_ID="your_id" \
  -e AZURE_CLIENT_SECRET="your_secret" \
  -e AZURE_TENANT_ID="your_tenant" \
  ai-retriever
```

### Option 4: AWS Deployment

#### Lambda Function
```python
# lambda_function.py
from data_retriever import DataRetriever
import pandas as pd
import json

def lambda_handler(event, context):
    query = event.get('query')
    method = event.get('method', 'sql')
    
    # Load data (from S3 or local)
    df = pd.read_csv('data.csv')
    
    # Retrieve
    retriever = DataRetriever(use_sql=(method == 'sql'))
    result, metadata = retriever.retrieve(query, df)
    
    return {
        'statusCode': 200,
        'body': json.dumps({
            'rows': result.to_dict(),
            'metadata': metadata
        })
    }
```

#### EC2 Instance
```bash
# Install on EC2
sudo apt update
sudo apt install python3-pip
pip3 install -r requirements.txt

# Run as service
nohup streamlit run app_with_retriever.py &
```

### Option 5: Azure App Service

```bash
# Create App Service
az webapp create --resource-group myGroup --plan myPlan --name myApp --runtime "PYTHON|3.10"

# Deploy code
az webapp up --name myApp --runtime "PYTHON:3.10"

# Set environment variables
az webapp config appsettings set --resource-group myGroup --name myApp \
  --settings AZURE_CLIENT_ID="..." AZURE_CLIENT_SECRET="..." AZURE_TENANT_ID="..."
```

## Environment Configuration

### Required Variables
```
AZURE_CLIENT_ID       # Service principal ID
AZURE_CLIENT_SECRET   # Service principal secret
AZURE_TENANT_ID       # Azure tenant ID
AZURE_ENDPOINT        # OpenAI endpoint (already in code)
```

### Optional Variables
```
AZURE_DEPLOYMENT_NAME # Model deployment name (default: Brick)
DEBUG                 # Enable debug logging (true/false)
```

## Testing the Deployment

### Test 1: Authentication
```python
from token_manager import TokenManager

try:
    token = TokenManager().get_token()
    print("✅ Authentication successful")
except Exception as e:
    print(f"❌ Authentication failed: {e}")
```

### Test 2: Data Loading
```python
import pandas as pd

try:
    df = pd.read_csv("Hero SKU Analysis.csv")
    print(f"✅ Data loaded: {len(df)} rows")
except Exception as e:
    print(f"❌ Data loading failed: {e}")
```

### Test 3: SQL Retrieval
```python
from data_retriever import DataRetriever

retriever = DataRetriever(use_sql=True)
result, metadata = retriever.retrieve("Show me all Dell devices", df)
print(f"✅ SQL Retrieval: {len(result)} rows")
```

### Test 4: JSON Retrieval
```python
retriever = DataRetriever(use_sql=False)
result, metadata = retriever.retrieve("Show me all Dell devices", df)
print(f"✅ JSON Retrieval: {len(result)} rows")
```

### Test 5: Web Interface
```bash
streamlit run app_with_retriever.py --logger.level=debug
```

## Performance Optimization

### Caching Queries
```python
from functools import lru_cache

@lru_cache(maxsize=100)
def cached_retrieve(query_hash, method):
    return retriever.retrieve(query, df)
```

### Parallel Processing
```python
from multiprocessing import Pool

queries = ["Query 1", "Query 2", "Query 3"]
with Pool(3) as p:
    results = p.map(lambda q: retriever.retrieve(q, df), queries)
```

### Database Caching
```python
import sqlite3

# Cache results in SQLite
conn = sqlite3.connect('cache.db')
result.to_sql('results', conn, if_exists='append')
```

## Monitoring & Logging

### Enable Debug Logging
```python
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)
```

### Monitor Token Usage
```python
from token_manager import TokenManager

tm = TokenManager()
token = tm.get_token()
print(f"Token expires: {tm._expiry}")
```

### Log Query Performance
```python
import time

start = time.time()
result, metadata = retriever.retrieve(query, df)
elapsed = time.time() - start

print(f"Query completed in {elapsed:.2f}s")
print(f"Rows returned: {metadata['rows_returned']}")
```

## Troubleshooting Deployment

### Issue: Module Not Found
```
ModuleNotFoundError: No module named 'openai'
```
**Solution:**
```bash
pip install -r requirements.txt
```

### Issue: Azure Authentication Failed
```
CredentialUnavailableError: Failed to acquire a token
```
**Solution:**
```bash
az login
# or set environment variables
```

### Issue: Token Expired
```
InvalidAuthenticationTokenError
```
**Solution:** Automatic refresh via TokenManager (no action needed)

### Issue: Out of Memory
```
MemoryError: Unable to allocate...
```
**Solution:** 
- Use smaller datasets
- Enable pagination
- Use SQL aggregations instead of loading all data

### Issue: Slow Queries
```
Query takes >10 seconds
```
**Solution:**
- Use SQL method for aggregations
- Add more specific filters
- Use smaller datasets

## Production Checklist

- [ ] Error handling implemented
- [ ] Logging configured
- [ ] Authentication verified
- [ ] Data access verified
- [ ] Performance tested
- [ ] Load testing completed
- [ ] Security review done
- [ ] Backup/recovery plan ready
- [ ] Documentation updated
- [ ] Team trained

## Rollback Plan

```bash
# If deployment fails:
git revert HEAD
git push origin main

# Or restore from backup:
cp backup/data_retriever.py .
```

## Maintenance

### Regular Tasks
- [ ] Monitor token usage
- [ ] Check logs for errors
- [ ] Update dependencies monthly
- [ ] Test with new data samples
- [ ] Verify Azure credentials still valid

### Monthly Updates
```bash
pip list --outdated
pip install --upgrade -r requirements.txt
```

## Support & Help

### Documentation Files
- `README.md` - Full documentation
- `QUICK_START.md` - 5-minute start
- `INTEGRATION_GUIDE.md` - Advanced integration
- `SYSTEM_SUMMARY.md` - Architecture overview

### Debugging
```bash
# Run with debug output
streamlit run app_with_retriever.py --logger.level=debug

# Test individual components
python -m pytest tests/
```

### Getting Help
1. Check logs: `streamlit run app_with_retriever.py --logger.level=debug`
2. Review documentation
3. Test with example queries
4. Verify Azure credentials
5. Check data file integrity

---

**Deployment Status:** ✅ Ready for Production  
**Last Updated:** November 2025
