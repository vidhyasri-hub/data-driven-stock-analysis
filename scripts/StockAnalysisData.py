#import pip
import os
import yaml
import pandas as pd

all_data = []

#Data Extraction and Transformation:
#Data is provided in YAML format, organized by months.
#Within each month's folder, there are date-wise data entries.
#The task is to extract this data from the YAML file and transform it into a CSV format, organized by symbols 
#This will result in 50 CSV files after the extraction process, one for each symbol or data category


# Step 1: Traverse all folders and files
for root, dirs, files in os.walk('data'):
    for file in files:
        if file.endswith('.yaml'):
            file_path = os.path.join(root, file)
            #print(f"Processing file: {file_path}")
            
            # Step 2: Open each YAML file
            with open(file_path, 'r') as f:
                data = yaml.safe_load(f)
                
                # Step 3: Add data to list
                all_data.extend(data)

# Step 4: Convert to DataFrame
df = pd.DataFrame(all_data)

print(df.head())

output_folder = 'data/output_csv'

for symbol, group in df.groupby('Ticker'):
    group = group.sort_values('date')
    file_path = os.path.join(output_folder, f'{symbol}.csv')
    group.to_csv(file_path, index=False)

# used os.walk to traverse multiple folders containing YAML files. 
# For each file, loaded the data using PyYAML and combined it 
# into a single dataset. 
# Then converted it into a Pandas DataFrame and grouped the data 
# by ticker symbol to generate separate CSV files for each stock.”

#create all Database setup using PostGressQL in terminal
#1. Install PostgreSQL:
#2. start the PostgreSQL service:
#3. Create a new database: stock_analysis_database
#4. Connect to the database: \c stock_analysis_database
#5. pip install psycopg2-binary sqlalchemy in psql terminal

from sqlalchemy import create_engine

engine = create_engine("postgresql+psycopg2://vidhyasri@localhost:5432/stock_analysis_database")

for file in os.listdir(output_folder):
    if file.endswith(".csv"):
        
        file_path = os.path.join(output_folder, file)
        df = pd.read_csv(file_path)
        
        # Add symbol column (safe)
        df['symbol'] = file.replace('.csv', '')
        
        df.to_sql(
            name='stocks_data',
            con=engine,
            if_exists='append',
            index=False
        )

print("All CSV files loaded successfully!")

query = "SELECT * FROM stocks_data"
df = pd.read_sql(query, engine)

df.head()

# #DATA PREPARATION
# df['date'] = pd.to_datetime(df['date'])
# df = df.sort_values(['symbol', 'date'])

# #YEARLY RETURN (CORE KPI)
# # Return = (Last Price - First Price) / First Price) * 100

# yearly = df.groupby('symbol').agg(
#     first_price=('close', 'first'),
#     last_price=('close', 'last')
# ).reset_index()

# yearly['yearly_return'] = (
#     (yearly['last_price'] - yearly['first_price']) / yearly['first_price']
# ) * 100

# # Get top 10 green stocks
# top_10_green = yearly.sort_values('yearly_return', ascending=False).head(10)
# top_10_green

# # Get top 10 red stocks
# top_10_loss = yearly.sort_values('yearly_return').head(10)
# top_10_loss

# #MARKET SUMMARY

# # 1. Green vs Red Stocks
# green_stocks = (yearly['yearly_return'] > 0).sum()
# red_stocks = (yearly['yearly_return'] <= 0).sum()

# # 2. Average Price
# avg_price = df['close'].mean()
# #3. Average Volume
# avg_volume = df['volume'].mean()

# # FInal Summary Table
# market_summary = pd.DataFrame({
#     "Green Stocks": [green_stocks],
#     "Red Stocks": [red_stocks],
#     "Avg Price": [avg_price],
#     "Avg Volume": [avg_volume]
# })

# market_summary

# # VOLATILITY ANALYSIS
# #1. Calculate daily returns
# df['daily_return'] = df.groupby('symbol')['close'].pct_change()

# #2. Calculate volatility (standard deviation of daily returns)
# volatility = df.groupby('symbol')['daily_return'].std().reset_index()
# volatility.columns = ['symbol', 'volatility']
# #3. Get top 10 most volatile stocks
# top_10_volatile = volatility.sort_values('volatility', ascending=False).head(10)
# top_10_volatile

# #VISUALIZATION (BAR CHART)
# import matplotlib.pyplot as plt

# plt.figure()

# plt.bar(top_10_volatile['symbol'], top_10_volatile['volatility'])

# plt.xlabel("Stock Symbol")
# plt.ylabel("Volatility")
# plt.title("Top 10 Most Volatile Stocks")

# plt.xticks(rotation=45)

# plt.show()