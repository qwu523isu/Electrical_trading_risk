# Step3_real_time_monitoring.py
import os
import time
import pandas as pd
import numpy as np
from collections import defaultdict, deque
from datetime import datetime

# ---------------------------
# Paths & output preparation
# ---------------------------
base_path = r"G:\My Drive\1_Career\Interview_2025\tower_research"
output_dir = os.path.join(base_path, "output")
step1_dir = os.path.join(output_dir, "step1")
step3_dir = os.path.join(output_dir, "step3")
os.makedirs(step3_dir, exist_ok=True)

trade_file = os.path.join(step1_dir, "simulated_trade_data.csv")  # stream from Step1
alert_csv = os.path.join(step3_dir, "alerts.csv")

# ---------------------------
# Config / Limits
# ---------------------------
CONFIG = {
    "INTERVAL_SEC": 0.25,
    "ROLLING_WINDOW_Z": 10,
    "Z_THRESHOLD": 3.0,
    "VAR_WINDOW": 20,
    "VAR_ALPHA": 0.05,
    "OPTION_MULTIPLIER": 100,
    "MAX_ORDER_VOLUME_SPOT": 10_000,
    "MAX_ORDER_VOLUME_OPT": 1_000,
    "MAX_NOTIONAL_PER_ORDER": 2_000_000,
    "DAILY_LOSS_LIMIT_BY_PORTFOLIO": -200_000,
    "PORTFOLIO_EXPOSURE_CAP": 20_000_000,
    "COUNTERPARTY_EXPOSURE_CAP": 25_000_000,
    "ENABLE_KILL_SWITCH": True
}

# ---------------------------
# State
# ---------------------------
last_price = defaultdict(lambda: None)
portfolio_pnl = defaultdict(float)
portfolio_pnl_trades = defaultdict(lambda: deque(maxlen=CONFIG["VAR_WINDOW"]))
portfolio_exposure = defaultdict(float)
counterparty_exposure = defaultdict(float)
rolling_vals_by_instr = defaultdict(lambda: deque(maxlen=CONFIG["ROLLING_WINDOW_Z"]))

# Initialize alert CSV
if not os.path.exists(alert_csv):
    pd.DataFrame(columns=[
        "timestamp","level","type","instrument_id","portfolio_id","counterparty_id",
        "message","notional","pnl","var","zscore"
    ]).to_csv(alert_csv, index=False)

def write_alert(level, atype, row, message, notional=None, pnl=None, var=None, z=None):
    payload = {
        "timestamp": datetime.utcnow().isoformat(),
        "level": level,
        "type": atype,
        "instrument_id": row.get("instrument_id", None),
        "portfolio_id": row.get("portfolio_id", None),
        "counterparty_id": row.get("counterparty_id", None),
        "message": message,
        "notional": notional if notional is not None else "",
        "pnl": pnl if pnl is not None else "",
        "var": var if var is not None else "",
        "zscore": z if z is not None else ""
    }
    df = pd.DataFrame([payload])
    df.to_csv(alert_csv, mode="a", index=False, header=False)
    print(f"ALERT [{level}] {message}")

# ---------------------------
# Helpers
# ---------------------------
def compute_notional(price, volume, option_type):
    if pd.isna(option_type):
        return float(price) * float(volume)
    else:
        return float(price) * float(volume) * CONFIG["OPTION_MULTIPLIER"]

def pre_trade_checks(row):
    msgs = []
    option_type = row.get("option_type", np.nan)
    vol = float(row["volume"])
    price = float(row["trade_price"])
    inst = row["instrument_id"]

    # Volume checks
    if pd.isna(option_type):
        if vol > CONFIG["MAX_ORDER_VOLUME_SPOT"]:
            msgs.append(f"Spot volume exceeded {vol} on {inst}")
    else:
        if vol > CONFIG["MAX_ORDER_VOLUME_OPT"]:
            msgs.append(f"Option contracts exceeded {vol} on {inst}")

    # Notional check
    notional = compute_notional(price, vol, option_type)
    if notional > CONFIG["MAX_NOTIONAL_PER_ORDER"]:
        msgs.append(f"Notional exceeded: {notional:,.0f} on {inst}")

    # Portfolio & counterparty projections
    port = row.get("portfolio_id")
    cpty = row.get("counterparty_id")
    if portfolio_exposure[port] + notional > CONFIG["PORTFOLIO_EXPOSURE_CAP"]:
        msgs.append(f"Portfolio exposure cap breach for {port}")
    if counterparty_exposure[cpty] + notional > CONFIG["COUNTERPARTY_EXPOSURE_CAP"]:
        msgs.append(f"Counterparty exposure cap breach for {cpty}")

    return (len(msgs) == 0), msgs, notional

def update_anomaly(instr, value):
    buf = rolling_vals_by_instr[instr]
    buf.append(float(value))
    arr = np.array(buf, dtype=float)
    if arr.size < 2:
        return 0.0
    z = (arr[-1] - arr.mean()) / arr.std(ddof=1)
    return z

def update_pnl_and_var(row):
    inst = row["instrument_id"]
    port = row["portfolio_id"]
    price = float(row["trade_price"])
    vol = float(row["volume"])

    prev = last_price[inst]
    if prev is None:
        trade_pnl = 0.0
    else:
        if pd.isna(row.get("option_type", np.nan)):
            trade_pnl = (price - prev) * vol
        else:
            trade_pnl = (price - prev) * vol * CONFIG["OPTION_MULTIPLIER"]

    last_price[inst] = price
    portfolio_pnl[port] += trade_pnl
    portfolio_pnl_trades[port].append(trade_pnl)

    arr = np.array(portfolio_pnl_trades[port], dtype=float)
    var_val = np.percentile(arr, 100 * CONFIG["VAR_ALPHA"]) if arr.size > 0 else 0.0
    return trade_pnl, portfolio_pnl[port], var_val

def kill_switch(reason):
    print(f"CRITICAL: Kill switch activated – {reason}")
    raise SystemExit()

# ---------------------------
# Main streaming loop
# ---------------------------
def run_stream():
    df = pd.read_csv(trade_file)
    df = df.sort_values("timestamp", ascending=True).reset_index(drop=True)

    print(f"Starting monitoring over {len(df)} trades...")

    for _, row in df.iterrows():
        row = row.to_dict()

        # 1) Pre-trade checks
        ok, msgs, notional = pre_trade_checks(row)
        if not ok:
            for msg in msgs:
                write_alert("ERROR", "PRE_TRADE", row, msg, notional=notional)
            if CONFIG["ENABLE_KILL_SWITCH"]:
                kill_switch("Pre-trade limit breach")
            else:
                continue

        # 2) Anomaly detection
        z = update_anomaly(row["instrument_id"], row["volume"])
        if abs(z) > CONFIG["Z_THRESHOLD"]:
            write_alert("WARNING", "ANOMALY", row, f"Volume anomaly z={z:.2f}", notional=notional, z=z)

        # 3) Update exposures
        portfolio_exposure[row["portfolio_id"]] += notional
        counterparty_exposure[row["counterparty_id"]] += notional

        # 4) PnL and VaR
        trade_pnl, cum_pnl, var_val = update_pnl_and_var(row)
        if cum_pnl < CONFIG["DAILY_LOSS_LIMIT_BY_PORTFOLIO"]:
            write_alert("ERROR", "DAILY_LOSS", row, f"PnL below limit {cum_pnl:,.0f}", pnl=cum_pnl)
            if CONFIG["ENABLE_KILL_SWITCH"]:
                kill_switch("Daily loss limit")

        if var_val < -50_000:
            write_alert("WARNING", "VAR", row, f"VaR breach {var_val:,.0f}", pnl=cum_pnl, var=var_val)

        # 5) Print normal trade info
        print(f"TRADE {row['trade_id']} {row['instrument_id']} "
              f"notional={notional:,.0f} pnl={trade_pnl:,.0f} cum_pnl={cum_pnl:,.0f}")

        time.sleep(CONFIG["INTERVAL_SEC"])

    print("Monitoring finished.")

if __name__ == "__main__":
    run_stream()
