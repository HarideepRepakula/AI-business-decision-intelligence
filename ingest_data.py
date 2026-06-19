import os
import pandas as pd
import sqlite3

# 1. Create SQLite database connection
conn = sqlite3.connect('business_intelligence.db')

# 2. Path where your CSV files are stored
data_path = './' 

print("--- Starting Data Ingestion ---")

# 3. Loop through every file in the data folder
for file in os.listdir(data_path):
    if file.endswith('.csv'):
        # Create a clean table name (e.g., 'olist_orders_dataset' -> 'orders')
        table_name = file.replace('olist_', '').replace('_dataset.csv', '').replace('.csv', '')
        
        print(f"Importing {file} into table: {table_name}...")
        
        # Load CSV into Pandas
        df = pd.read_csv(os.path.join(data_path, file))
        
        # Data Cleaning: Remove any duplicate rows if they exist
        df = df.drop_duplicates()
        
        # 4. Write the data to SQL
        # if_exists='replace' ensures that if you run this twice, it updates the data
        df.to_sql(table_name, conn, if_exists='replace', index=False)
        
        print(f"Success: {len(df)} rows imported.")

# 5. Close the connection
conn.close()
print("--- Ingestion Complete: business_intelligence.db is ready! ---")
