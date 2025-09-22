# Purpose: Generate synthetic trade data for spot and options trades | 生成现货和期权交易的合成数据
import pandas as pd
import numpy as np
from scipy.stats import norm
from datetime import datetime, timedelta
import random
import os

# Set up directory paths
base_path = r"G:\My Drive\1_Career\Interview_2025\tower_research"
output_dir = os.path.join(base_path, "output")
step1_dir = os.path.join(output_dir, "step1")
os.makedirs(step1_dir, exist_ok=True)

# Black-Scholes functions for option pricing
def black_scholes_call(S, K, T, r, sigma):
    d1 = (np.log(S / K) + (r + 0.5 * sigma**2) * T) / (sigma * np.sqrt(T))
    d2 = d1 - sigma * np.sqrt(T)
    call = S * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2)
    return call

def black_scholes_put(S, K, T, r, sigma):
    d1 = (np.log(S / K) + (r + 0.5 * sigma**2) * T) / (sigma * np.sqrt(T))
    d2 = d1 - sigma * np.sqrt(T)
    put = K * np.exp(-r * T) * norm.cdf(-d2) - S * norm.cdf(-d1)
    return put

# Parameters for options
S = 100  # Spot price for options pricing |期权定价的现货价格
r = 0.05  # Risk-free rate
T = 0.25  # Time to expiration (3 months)
sigma = 0.20  # Volatility
strikes = [80, 90, 100, 110, 120]  # Strikes for Deep ITM, ATM, Deep OTM | (深度实值、平值、深度虚值行权价)
current_time = datetime(2025, 9, 17, 22, 39)  # 10:39 PM EDT, Sep 17, 2025
n_option_trades = 10  # Number of synthetic option trades

# Generate original spot trade data
spot_data = {
    'trade_id': [f'TRD{i+1:04d}' for i in range(10)],
    'timestamp': [current_time - timedelta(seconds=i) for i in range(9, -1, -1)],
    'instrument_id': ['AAPL'] * 10,
    'option_type': [None] * 10,
    'strike': [None] * 10,
    'moneyness': [None] * 10,
    'trade_price': [150.25, 150.30, 150.20, 150.35, 150.28, 150.32, 150.27, 150.31, 150.29, 150.26],
    'volume': [100, 150, 120, 130, 5000, 140, 110, 160, 170, 125],
    'portfolio_id': ['PM1'] * 10,
    'counterparty_id': ['PB1'] * 10
}

# Generate original synthetic options trade data
np.random.seed(42)  # For reproducibility
option_data = {
    'trade_id': [],
    'timestamp': [],
    'instrument_id': [],
    'option_type': [],
    'strike': [],
    'moneyness': [],
    'trade_price': [],
    'volume': [],
    'portfolio_id': [],
    'counterparty_id': []
}

for i in range(n_option_trades):
    # Randomly select call or put | 随机选择看涨或看跌期权类型
    option_type = random.choice(['Call', 'Put'])
    strike = random.choice(strikes)
    
    # Calculate theoretical price
    if option_type == 'Call':
        price = black_scholes_call(S, strike, T, r, sigma)
        moneyness = 'Deep ITM' if strike < 95 else 'ATM' if strike == 100 else 'Deep OTM'
    else:
        price = black_scholes_put(S, strike, T, r, sigma)
        moneyness = 'Deep ITM' if strike > 105 else 'ATM' if strike == 100 else 'Deep OTM'
    
    # Add slight price noise to simulate market fluctuations
    price = round(price * (1 + np.random.normal(0, 0.02)), 2)  # ±2% noise | 添加轻微价格噪声以模拟市场波动
    volume = random.randint(50, 500)  # Random volume between 50-500 contracts | 随机生成50-500份合约的交易量
    timestamp = current_time - timedelta(seconds=random.randint(0, 3600))  # Within last hour | 随机生成过去一小时内的交易时间
    
    # Populate data
    option_data['trade_id'].append(f'TRD{i+11:04d}')
    option_data['timestamp'].append(timestamp)
    option_data['instrument_id'].append(f'AAPL_OPT_{strike}_{option_type}')
    option_data['option_type'].append(option_type)
    option_data['strike'].append(strike)
    option_data['moneyness'].append(moneyness)
    option_data['trade_price'].append(price)
    option_data['volume'].append(volume)
    option_data['portfolio_id'].append(random.choice(['PM1', 'PM2', 'PM3']))
    option_data['counterparty_id'].append(random.choice(['PB1', 'PB2']))

# Create DataFrames
spot_df = pd.DataFrame(spot_data)
option_df = pd.DataFrame(option_data)

# Combine spot and options data
df = pd.concat([spot_df, option_df], ignore_index=True)

# Sort by timestamp for realism
df = df.sort_values(by='timestamp', ascending=False).reset_index(drop=True)

# Display dataset
print(df)

# Save DataFrame as CSV in step1 directory
trade_data_csv_file_path = os.path.join(step1_dir, "simulated_trade_data.csv")
df.to_csv(trade_data_csv_file_path, index=False)
print(f"\nDataset saved to: {trade_data_csv_file_path}")