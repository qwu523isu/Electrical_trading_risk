# Trading Risk Detection System

## Overview
This project implements a trading risk detection system to generate synthetic trade data and monitor it for risks in both offline and real-time contexts. It consists of three Python scripts that handle data generation, offline risk analysis, and real-time monitoring. The system detects anomalies, calculates profit and loss (PnL), Value at Risk (VaR), option Greeks, and enforces exposure limits.

**中文概述**  
本项目实现了一个交易风险检测系统，用于生成合成交易数据并在离线和实时环境中监控风险。系统包含三个Python脚本，分别处理数据生成、离线风险分析和实时监控。系统能够检测异常、计算损益（PnL）、价值-at-风险（VaR）、期权希腊值，并强制执行敞口限制。

## Repository Structure
```
trading_risk_detection/
├── output/
│   ├── step1/
│   │   └── simulated_trade_data.csv       # Generated trade data
│   │                                      # 中文: 生成的交易数据
│   ├── step2/
│   │   ├── trade_data_with_risk.csv       # Trade data with risk metrics
│   │   ├── portfolio_exposure.csv         # Portfolio exposure summary
│   │   ├── counterparty_exposure.csv      # Counterparty exposure summary
│   │                                      # 中文: 包含风险指标的交易数据、投资组合敞口、交易对手敞口
│   └── step3/
│       └── alerts.csv                     # Real-time monitoring alerts
│                                          # 中文: 实时监控警报
├── Step1_create_trade_data.py             # Script to generate synthetic trade data
├── Step2_detect_anomalies.py              # Script for offline risk analysis
├── Step3_real_time_monitoring.py          # Script for real-time risk monitoring
└── README.md                              # Project documentation
# 中文: 项目结构
# ├── output/: 输出目录
# │   ├── step1/: 第一步输出
# │   ├── step2/: 第二步输出
# │   ├── step3/: 第三步输出
# ├── Step1_create_trade_data.py: 生成合成交易数据的脚本
# ├── Step2_detect_anomalies.py: 离线风险分析脚本
# ├── Step3_real_time_monitoring.py: 实时风险监控脚本
# ├── README.md: 项目文档
```

## Prerequisites
- **Python 3.8+**
- **Required Libraries**:
  - `pandas`
  - `numpy`
  - `scipy`
- Install dependencies:
  ```bash
  pip install pandas numpy scipy
  ```
- **中文先决条件**  
  - Python 3.8 或更高版本  
  - 所需库：`pandas`, `numpy`, `scipy`  
  - 安装依赖：
    ```bash
    pip install pandas numpy scipy
    ```

## Scripts Overview

### 1. Step1_create_trade_data.py
- **Purpose**: Generates synthetic trade data for spot and options trades, including trade IDs, timestamps, prices, volumes, and portfolio/counterparty details. Uses Black-Scholes for option pricing.
- **Output**: Saves `simulated_trade_data.csv` in `output/step1/`.
- **中文描述**：
  - 目的：生成现货和期权交易的合成数据，包括交易ID、时间戳、价格、交易量以及投资组合/交易对手信息。使用Black-Scholes模型进行期权定价。
  - 输出：在 `output/step1/` 中保存 `simulated_trade_data.csv`。

### 2. Step2_detect_anomalies.py
- **Purpose**: Performs offline risk analysis on the trade data, calculating:
  - Volume anomalies using Z-scores (window=5, threshold=3).
  - Trade-level and cumulative PnL.
  - VaR (5% confidence, window=5).
  - Option Greeks (Delta, Gamma, Vega) for options trades.
  - Portfolio and counterparty exposures.
- **Output**:
  - `trade_data_with_risk.csv`: Trade data with risk metrics.
  - `portfolio_exposure.csv`: Total notional exposure by portfolio.
  - `counterparty_exposure.csv`: Total notional exposure by counterparty.
- **中文描述**：
  - 目的：对交易数据进行离线风险分析，计算：
    - 使用Z分数检测交易量异常（窗口=5，阈值=3）。
    - 交易级别和累计损益（PnL）。
    - 价值-at-风险（VaR，5%置信水平，窗口=5）。
    - 期权交易的希腊值（Delta、Gamma、Vega）。
    - 投资组合和交易对手敞口。
  - 输出：
    - `trade_data_with_risk.csv`：包含风险指标的交易数据。
    - `portfolio_exposure.csv`：按投资组合的总名义敞口。
    - `counterparty_exposure.csv`：按交易对手的总名义敞口。

### 3. Step3_real_time_monitoring.py
- **Purpose**: Simulates real-time trade monitoring by streaming trades from `simulated_trade_data.csv` and enforcing risk limits:
  - Volume limits (spot: ≤10,000; options: ≤1,000 contracts).
  - Notional limit per trade (≤$2M).
  - Portfolio exposure cap (≤$20M).
  - Counterparty exposure cap (≤$25M).
  - Daily PnL limit (≥-$200,000).
  - VaR monitoring (threshold: -$50,000).
  - Volume anomaly detection (Z-score, window=10, threshold=3).
- **Features**:
  - Generates alerts for violations, saved to `alerts.csv`.
  - Activates a kill switch for critical breaches if enabled.
- **中文描述**：
  - 目的：通过从 `simulated_trade_data.csv` 流式读取交易数据，模拟实时交易监控并强制执行风险限制：
    - 交易量限制（现货：≤10,000；期权：≤1,000份合约）。
    - 每笔交易名义价值限制（≤200万美元）。
    - 投资组合敞口上限（≤2000万美元）。
    - 交易对手敞口上限（≤2500万美元）。
    - 每日损益限制（≥-20万美元）。
    - 价值-at-风险监控（阈值：-5万美元）。
    - 交易量异常检测（Z分数，窗口=10，阈值=3）。
  - 功能：
    - 为违规行为生成警报，保存到 `alerts.csv`。
    - 如果启用，激活紧急停止开关以应对严重违规。

## How to Run
1. **Set Up Directory**:
   - Ensure the base directory is set correctly in all scripts (`base_path = r"G:\My Drive\1_Career\Interview_2025\tower_research"`). Update if necessary.
   - 中文：确保所有脚本中的基本目录设置正确（`base_path = r"G:\My Drive\1_Career\Interview_2025\tower_research"`）。如有需要，请更新。

2. **Run Scripts Sequentially**:
   ```bash
   python Step1_create_trade_data.py
   python Step2_detect_anomalies.py
   python Step3_real_time_monitoring.py
   ```
   - **Step 1**: Generates `simulated_trade_data.csv`.
   - **Step 2**: Analyzes the data and produces risk metric CSVs in `output/step2/`.
   - **Step 3**: Monitors trades in real-time, producing `alerts.csv` in `output/step3/`.
   - 中文：
     ```bash
     python Step1_create_trade_data.py
     python Step2_detect_anomalies.py
     python Step3_real_time_monitoring.py
     ```
     - 步骤1：生成 `simulated_trade_data.csv`。
     - 步骤2：在 `output/step2/` 中分析数据并生成风险指标CSV。
     - 步骤3：实时监控交易，在 `output/step3/` 中生成 `alerts.csv`。

3. **Check Outputs**:
   - Verify CSV files in `output/step1/`, `output/step2/`, and `output/step3/`.
   - Monitor console output for trade details and alerts during Step 3.
   - 中文：检查 `output/step1/`、`output/step2/` 和 `output/step3/` 中的CSV文件。在步骤3期间，监控控制台输出以查看交易详情和警报。

## Notes
- **Data Consistency**: Ensure the spot price used in `Step1_create_trade_data.py` (S=100) aligns with assumptions in `Step2_detect_anomalies.py` and `Step3_real_time_monitoring.py` for accurate risk calculations.
- **Scalability**: For production use, consider integrating with a real-time data feed (e.g., Kafka) and optimizing for large datasets.
- **Customization**: Adjust risk limits in `CONFIG` (Step 3) or window/threshold parameters (Steps 2 and 3) to suit specific needs.
- **中文注意事项**：
  - 数据一致性：确保 `Step1_create_trade_data.py` 中使用的现货价格（S=100）与 `Step2_detect_anomalies.py` 和 `Step3_real_time_monitoring.py` 的假设一致，以保证风险计算的准确性。
  - 可扩展性：对于生产环境，考虑与实时数据流（如Kafka）集成，并优化处理大数据集。
  - 定制化：在 `CONFIG`（步骤3）中调整风险限制，或在步骤2和3中调整窗口/阈值参数以满足特定需求。

## Example Output
- **Step 1**: Creates a CSV with 20 trades (10 spot, 10 options).
- **Step 2**: Adds columns like `z_score`, `trade_pnl`, `cum_pnl`, `var`, `delta`, `gamma`, `vega` to the trade data.
- **Step 3**: Logs alerts for volume anomalies, limit breaches, or VaR violations, e.g., `ALERT [ERROR] Spot volume exceeded 5000 on AAPL`.
- **中文示例输出**：
  - 步骤1：生成包含20笔交易（10笔现货，10笔期权）的CSV。
  - 步骤2：在交易数据中添加列，如 `z_score`、`trade_pnl`、`cum_pnl`、`var`、`delta`、`gamma`、`vega`。
  - 步骤3：记录交易量异常、限制违规或VaR违规的警报，例如 `ALERT [ERROR] Spot volume exceeded 5000 on AAPL`。

## Future Improvements
- Add visualizations for PnL, VaR, or anomalies.
- Enhance error handling for missing or malformed input files.
- Incorporate trade direction (buy/sell) for accurate exposure netting.
- **中文未来改进**：
  - 添加损益、VaR或异常的可视化。
  - 增强对缺失或格式错误输入文件的错误处理。
  - 纳入交易方向（买入/卖出）以实现准确的敞口净额计算。