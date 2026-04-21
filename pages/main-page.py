import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import streamlit as st
import pandas as pd
#from database.db_connection import engine
from database.db_connection import get_engine
import matplotlib.pyplot as plt



# ------------------ CONFIG ------------------
st.set_page_config(page_title="Stock Dashboard", layout="wide")

st.title("📊 Data-Driven Stock Analysis Dashboard")

# ------------------ LOAD DATA ------------------
engine = get_engine()
df = pd.read_sql("SELECT * FROM stocks_data", engine)

print(df.head())

# ------------------ LOAD DATA ------------------
@st.cache_data
def load_data():
    query = "SELECT * FROM stocks_data"
    df = pd.read_sql(query, engine)
    df['date'] = pd.to_datetime(df['date'])
    df = df.sort_values(['symbol', 'date'])
    return df

df = load_data()


# ------------------ KPI CALCULATIONS ------------------
yearly = df.groupby('symbol').agg(
    first_price=('close', 'first'),
    last_price=('close', 'last')
).reset_index()

yearly['yearly_return'] = (
    (yearly['last_price'] - yearly['first_price']) / yearly['first_price']
) * 100

green = (yearly['yearly_return'] > 0).sum()
red = (yearly['yearly_return'] <= 0).sum()

avg_price = df['close'].mean()
avg_volume = df['volume'].mean()

# ------------------ KPI DISPLAY ------------------
col1, col2, col3, col4 = st.columns(4)

col1.metric("🟢 Green Stocks", green)
col2.metric("🔴 Red Stocks", red)
col3.metric("💰 Avg Price", round(avg_price, 2))
col4.metric("📊 Avg Volume", round(avg_volume, 2))

# ------------------ TOP GAINERS & LOSERS ------------------
col5, col6 = st.columns(2)

with col5:
    st.subheader("📈 Top 10 Gainers")
    top_green = yearly.sort_values('yearly_return', ascending=False).head(10)
    st.dataframe(top_green, use_container_width=True)

with col6:
    st.subheader("📉 Top 10 Losers")
    top_loss = yearly.sort_values('yearly_return').head(10)
    st.dataframe(top_loss, use_container_width=True)

# ------------------ VOLATILITY ------------------
df['daily_return'] = df.groupby('symbol')['close'].pct_change()

volatility = df.groupby('symbol')['daily_return'].std().reset_index()
volatility.columns = ['symbol', 'volatility']

top_vol = volatility.sort_values('volatility', ascending=False).head(10)

st.subheader("🔥 Top 10 Most Volatile Stocks")

st.bar_chart(top_vol.set_index('symbol'))

# ------------------ STOCK TREND ------------------
st.subheader("📊 Stock Price Trend")

selected_stock = st.selectbox(
    "Select Stock",
    df['symbol'].unique()
)

filtered_df = df[df['symbol'] == selected_stock]

fig, ax = plt.subplots()
ax.plot(filtered_df['date'], filtered_df['close'])

ax.set_title(f"{selected_stock} Price Trend")
ax.set_xlabel("Date")
ax.set_ylabel("Price")

st.pyplot(fig)

# Daily return formula 
#(Close - Previous Close) / Previous Close

# Cumulative return formula
# (1 + daily_return).cumprod() - 1

# ------------------ DAILY RETURN ------------------
df['daily_return'] = df.groupby('symbol')['close'].pct_change()

# ------------------ CUMULATIVE RETURN ------------------
df['cumulative_return'] = (
    (1 + df['daily_return'])
    .groupby(df['symbol'])
    .cumprod() - 1
)

#FIND TOP 5 STOCKS
# 👉 Based on final cumulative return

latest_returns = df.groupby('symbol')['cumulative_return'].last().reset_index()

top5 = latest_returns.sort_values(
    'cumulative_return', ascending=False
).head(5)

top5_symbols = top5['symbol'].tolist()

#FILTER DATA FOR TOP 5 STOCKS
top5_df = df[df['symbol'].isin(top5_symbols)]

#📈PLOT LINE CHART (MATPLOTLIB)
import matplotlib.pyplot as plt

st.subheader("📈 Cumulative Return (Top 5 Stocks)")

fig, ax = plt.subplots()

for symbol in top5_symbols:
    stock_data = top5_df[top5_df['symbol'] == symbol]
    ax.plot(
        stock_data['date'],
        stock_data['cumulative_return'],
        label=symbol
    )

ax.set_title("Top 5 Performing Stocks (Cumulative Return)")
ax.set_xlabel("Date")
ax.set_ylabel("Cumulative Return")
ax.legend()

st.pyplot(fig)

# if we want cleaner visualization, we can multiply cumulative return by 100 to get percentage values.
# ax.plot(stock_data['date'], stock_data['cumulative_return'] * 100)



# Sector-wise Performance:

#stocks_data (PostgreSQL)
#        +
#sector_mapping.csv
 #       ↓
#Merge → Calculate returns → Group by sector → Plot
sector_df = pd.read_csv("data/sector_data.csv")

# we need to split the symbol column 
# split(":") → splits into 2 parts
# [-1] → takes last part
# strip() → removes spaces
sector_df['symbol'] = sector_df['Symbol'].apply(
    lambda x: x.split(":")[-1].strip()
)
sector_df = sector_df[['symbol', 'sector']]

print(df['symbol'].unique())


#MERGE WITH STOCK DATA
df = df.merge(sector_df, on='symbol', how='left')

df['sector'] = df['sector'].fillna("Unknown")

#CALCULATE YEARLY RETURN (PER STOCK)
yearly = df.groupby('symbol').agg(
    first_price=('close', 'first'),
    last_price=('close', 'last'),
    sector=('sector', 'first')
).reset_index()

yearly['yearly_return'] = (
    (yearly['last_price'] - yearly['first_price']) / yearly['first_price']
) * 100

# SECTOR-WISE PERFORMANCE
sector_performance = yearly.groupby('sector').agg(
    avg_return=('yearly_return', 'mean'),
    stock_count=('symbol', 'count')
).reset_index()

sector_performance = sector_performance.sort_values(
    'avg_return', ascending=False
)

#VISUALIZATION
import matplotlib.pyplot as plt

st.subheader("🏭 Sector-wise Performance")

fig, ax = plt.subplots(figsize=(14, 8))

ax.bar(
    sector_performance['sector'],
    sector_performance['avg_return']
)

ax.set_title("Average Yearly Return by Sector")
ax.set_xlabel("Sector")
ax.set_ylabel("Average Return (%)")

plt.xticks(rotation=45, ha='right')

plt.tight_layout()

st.pyplot(fig)

#selected_sector = st.selectbox(
   # "Select Sector",
   # sector_performance['sector'].unique())
#########################

# Stock prices → Daily returns → Pivot → Correlation → Heatmap
df = df.sort_values(['symbol', 'date'])

df['daily_return'] = df.groupby('symbol')['close'].pct_change()

#pivot_df = df.pivot(index='date', columns='symbol', values='daily_return')

pivot_df = df.pivot_table(
    index='date',
    columns='symbol',
    values='daily_return',
    aggfunc='mean'   # handles duplicates
)

pivot_df = pivot_df.dropna(axis=1, how='all')   # remove empty stocks
pivot_df = pivot_df.fillna(0)                  # fill missing values

top_symbols = df['symbol'].value_counts().head(25).index
pivot_df = pivot_df[top_symbols]


corr_matrix = pivot_df.corr()


import matplotlib.pyplot as plt

st.subheader("📊 Stock Price Correlation Heatmap")

fig, ax = plt.subplots(figsize=(12, 10))

cax = ax.matshow(corr_matrix)

fig.colorbar(cax)

ax.set_xticks(range(len(corr_matrix.columns)))
ax.set_yticks(range(len(corr_matrix.columns)))

ax.set_xticklabels(corr_matrix.columns, rotation=90)
ax.set_yticklabels(corr_matrix.columns)

plt.tight_layout()

st.pyplot(fig)

# 5. Top 5 Gainers and Losers (Month-wise):
#For each month:
   #→ Calculate return per stock
   #→ Pick Top 5 gainers
   #→ Pick Top 5 losers
   #→ Plot bar charts

   #create month column
df['month'] = df['date'].dt.to_period('M')

#CALCULATE MONTHLY RETURN
#grouped by symbol and month
monthly = df.groupby(['symbol', 'month']).agg(
    first_price=('close', 'first'),
    last_price=('close', 'last')
).reset_index()

monthly['monthly_return'] = (
    (monthly['last_price'] - monthly['first_price']) / monthly['first_price']
) * 100

#LOOP THROUGH EACH MONTH
months = monthly['month'].unique()

#Select Month
selected_month = st.selectbox(
    "Select Month",
    sorted(months)
)

# filter data for selected month
month_data = monthly[monthly['month'] == selected_month]

# Get top 5 gainers and losers
top_gainers = month_data.sort_values(
    'monthly_return', ascending=False
).head(5)

top_losers = month_data.sort_values(
    'monthly_return'
).head(5)

#plot Side-by-Side charts for gainers and losers
import matplotlib.pyplot as plt

col1, col2 = st.columns(2)

# GAINERS
with col1:
    st.subheader(f"📈 Top Gainers - {selected_month}")
    
    fig, ax = plt.subplots()
    ax.bar(top_gainers['symbol'], top_gainers['monthly_return'])
    ax.set_ylabel("Return (%)")
    plt.xticks(rotation=45)
    
    st.pyplot(fig)

# LOSERS
with col2:
    st.subheader(f"📉 Top Losers - {selected_month}")
    
    fig, ax = plt.subplots()
    ax.bar(top_losers['symbol'], top_losers['monthly_return'])
    ax.set_ylabel("Return (%)")
    plt.xticks(rotation=45)
    
    st.pyplot(fig)