import pandas as pd
import numpy as np
import os
from scipy.stats import norm

# Load data from step1
base_path = r"G:\My Drive\1_Career\Interview_2025\tower_research"
step1_dir = os.path.join(base_path, "output", "step1")
csv_file_path = os.path.join(step1_dir, "simulated_trade_data.csv")

# ==============================
# Utility: Black-Scholes Greeks
# ==============================
def bs_greeks(S, K, T, r, sigma, option_type):
    """Return Delta, Gamma, Vega for a given option."""
    if T <= 0 or sigma <= 0:  # safeguard
        return 0.0, 0.0, 0.0
    
    d1 = (np.log(S / K) + (r + 0.5 * sigma**2) * T) / (sigma * np.sqrt(T))
    d2 = d1 - sigma * np.sqrt(T)

    if option_type == "Call":
        delta = norm.cdf(d1)
    else:  # Put
        delta = -norm.cdf(-d1)

    gamma = norm.pdf(d1) / (S * sigma * np.sqrt(T))
    vega = S * norm.pdf(d1) * np.sqrt(T)

    return delta, gamma, vega

# ==============================
# Anomaly detection
# ==============================
def detect_anomalies(df, column='volume', window=5, threshold=3):
    result_df = df.copy()
    result_df['rolling_mean'] = result_df[column].rolling(window=window, min_periods=1).mean()
    result_df['rolling_std'] = result_df[column].rolling(window=window, min_periods=1).std()
    result_df['z_score'] = (result_df[column] - result_df['rolling_mean']) / result_df['rolling_std']
    result_df['is_anomaly'] = result_df['z_score'].abs() > threshold
    return result_df

# ==============================
# PnL and VaR
# ==============================
def calculate_pnl(df):
    df = df.copy()
    df['mid_price'] = df['trade_price'].shift(1).fillna(df['trade_price'])
    df['trade_pnl'] = (df['trade_price'] - df['mid_price']) * df['volume']
    df['cum_pnl'] = df['trade_pnl'].cumsum()
    return df

def calculate_var(df, window=5, alpha=0.05):
    df = df.copy()
    df['var'] = df['trade_pnl'].rolling(window=window, min_periods=1)\
                    .apply(lambda x: np.percentile(x, 100 * alpha))
    return df

# ==============================
# Portfolio & Counterparty Exposure
# ==============================
def aggregate_exposures(df):
    df = df.copy()
    df['notional'] = df['trade_price'] * df['volume']

    portfolio_expo = df.groupby('portfolio_id')['notional'].sum().reset_index()
    counterparty_expo = df.groupby('counterparty_id')['notional'].sum().reset_index()

    return portfolio_expo, counterparty_expo

# ==============================
# Main Execution
# ==============================
df = pd.read_csv(csv_file_path)

# Step 1: anomaly detection
df = detect_anomalies(df, column='volume')

# Step 2: PnL + VaR
df = calculate_pnl(df)
df = calculate_var(df, window=5, alpha=0.05)

# Step 3: Greeks for options only
spot_price = 100  # assumed spot for greeks calc
r, T, sigma = 0.05, 0.25, 0.20  # same as in Step1
df['delta'] = 0.0
df['gamma'] = 0.0
df['vega'] = 0.0

for i, row in df.iterrows():
    if pd.notnull(row['option_type']):
        d, g, v = bs_greeks(spot_price, row['strike'], T, r, sigma, row['option_type'])
        df.at[i, 'delta'] = d * row['volume']
        df.at[i, 'gamma'] = g * row['volume']
        df.at[i, 'vega'] = v * row['volume']

# Step 4: portfolio & counterparty exposures
portfolio_expo, counterparty_expo = aggregate_exposures(df)

# ==============================
# Save results
# ==============================
output_dir = os.path.join(base_path, "output", "step2")
os.makedirs(output_dir, exist_ok=True)

trade_output = os.path.join(output_dir, "trade_data_with_risk.csv")
df.to_csv(trade_output, index=False)

portfolio_output = os.path.join(output_dir, "portfolio_exposure.csv")
portfolio_expo.to_csv(portfolio_output, index=False)

counterparty_output = os.path.join(output_dir, "counterparty_exposure.csv")
counterparty_expo.to_csv(counterparty_output, index=False)

print(f"Saved trade-level risk data to: {trade_output}")
print(f"Saved portfolio exposure to: {portfolio_output}")
print(f"Saved counterparty exposure to: {counterparty_output}")
