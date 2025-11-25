# example_usage.py
"""
Example usage of the DataRetriever system
Demonstrates both SQL-based and JSON-based retrieval approaches
"""

import pandas as pd
from data_retriever import DataRetriever
import json


def print_section(title):
    """Print a formatted section header."""
    print(f"\n{'='*80}")
    print(f"  {title}")
    print('='*80)


def run_example(retriever, df, query, method_name):
    """Run a single example query."""
    print(f"\n📌 Query: {query}")
    print(f"📍 Method: {method_name}")
    print("-" * 80)
    
    try:
        result_df, metadata = retriever.retrieve(query, df)
        
        # Print results
        print(f"\n✅ Results: {metadata['rows_returned']} rows found\n")
        
        if metadata['rows_returned'] > 0:
            print(result_df.to_string())
        else:
            print("No matching records found.")
        
        # Print metadata based on method
        print(f"\n📊 Query Details:")
        if metadata.get('method') == 'SQL':
            print(f"  - SQL Query: {metadata.get('sql_query', 'N/A')}")
        else:
            print(f"  - Interpreted Query: {metadata.get('parsed_query', {}).get('understood_query', 'N/A')}")
            print(f"  - Filters Applied: {len(metadata.get('filters_applied', []))}")
        
        print(f"  - Columns Selected: {', '.join(metadata['columns_selected'][:5])}")
        
        return True
    
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Main example runner."""
    
    print_section("🤖 AI Data Retriever - SQL & JSON Methods Demo")
    
    # Step 1: Load data
    print("\n📂 Loading dataset...")
    try:
        df = pd.read_csv("Hero SKU Analysis.csv")
        print(f"✅ Loaded {len(df)} rows with {len(df.columns)} columns")
    except FileNotFoundError:
        print("❌ File 'Hero SKU Analysis.csv' not found in current directory")
        print("   Please ensure the CSV file exists before running this example")
        return
    
    # SQL-Based Examples
    print_section("Running SQL-Based Queries")
    print("\n🔍 SQL-Based Retriever uses pandasql for direct database-like queries")
    
    sql_retriever = DataRetriever(use_sql=True)
    
    sql_queries = [
        "Show me all Dell products",
        "Which Hero notebooks have 16GB memory?",
        "Show Dell and Lenovo devices with Ryzen processors",
        "Find all devices with MSRP greater than 1000",
        "How many Hero model devices are in the dataset?",
    ]
    
    sql_success = 0
    for query in sql_queries[:3]:  # Run first 3 to avoid too much output
        if run_example(sql_retriever, df, query, "SQL"):
            sql_success += 1
        print("\n" + "-"*80)
    
    # JSON-Based Examples
    print_section("Running JSON-Based Queries")
    print("\n🔍 JSON-Based Retriever uses structured filter parsing")
    
    json_retriever = DataRetriever(use_sql=False)
    
    json_queries = [
        "Show me all Dell laptops",
        "Find Hero notebooks with at least 16GB memory",
        "List Lenovo devices with high storage",
    ]
    
    json_success = 0
    for query in json_queries[:2]:  # Run first 2 to avoid too much output
        if run_example(json_retriever, df, query, "JSON"):
            json_success += 1
        print("\n" + "-"*80)
    
    # Summary
    print_section("📊 Comparison Summary")
    print("""
    ✅ SQL-Based Approach:
       - Direct SQL query generation
       - Better for aggregations and complex queries
       - Supports GROUP BY, ORDER BY, etc.
       - Use when: You need specific metrics, comparisons, or complex logic
    
    ✅ JSON-Based Approach:
       - Structured filter parsing
       - Better for simple filtering operations
       - More predictable and explainable
       - Use when: You need basic row filtering and column selection
    
    Both methods:
    - Use Azure OpenAI for natural language understanding
    - Integrate with token_manager for authentication
    - Reference DATA_DICTIONARY from context.py
    """)
    
    # Interactive mode
    print_section("🎯 Try Your Own Queries")
    print("\nEnter your own queries to test both methods:")
    print("- Type 'sql' to use SQL-based retriever")
    print("- Type 'json' to use JSON-based retriever")
    print("- Type 'exit' to quit\n")
    
    while True:
        method = input("Select method (sql/json/exit): ").strip().lower()
        
        if method == 'exit':
            print("\n👋 Goodbye!")
            break
        
        if method not in ['sql', 'json']:
            print("⚠️  Please enter 'sql', 'json', or 'exit'\n")
            continue
        
        query = input("Enter your query: ").strip()
        
        if not query:
            print("⚠️  Please enter a valid query\n")
            continue
        
        retriever = DataRetriever(use_sql=(method == 'sql'))
        run_example(retriever, df, query, method.upper())
        print("\n" + "="*80)


if __name__ == "__main__":
    main()
