import pandas as pd
from strategies.strategy_1min import get_1min_confirmation
from strategies.strategy_3min import get_3min_filter
from strategies.strategy_5min import get_5min_signals

# Load signals
signals_5min = get_5min_signals()
confirm_1min = get_1min_confirmation()
filter_3min = get_3min_filter()

# Align timestamps
signals_5min["timestamp"] = pd.to_datetime(signals_5min["datetime"])
confirm_1min["timestamp"] = pd.to_datetime(confirm_1min["datetime"])
filter_3min["timestamp"] = pd.to_datetime(filter_3min["datetime"])

# Merge confirmations
merged = signals_5min.merge(confirm_1min, on="timestamp", how="inner")
merged = merged.merge(filter_3min, on="timestamp", how="inner")

# Final entry condition
merged["valid_entry"] = (
    (merged["signal_5min"] == 1) &
    (merged["confirm_1min"] == 1) &
    (merged["filter_3min"] == 1)
)

# Simulate trades
merged["entry_price"] = merged["close"]
merged["tp"] = merged["entry_price"] + 0.0015  # Take profit
merged["sl"] = merged["entry_price"] - 0.0010  # Stop loss
merged["exit_price"] = merged["tp"]  # Simplified: assume TP hit
merged["pnl"] = merged["exit_price"] - merged["entry_price"]

# Export trades
merged[merged["valid_entry"]].to_csv("trade_log.csv", index=False)
print("Trades exported to trade_log.csv")