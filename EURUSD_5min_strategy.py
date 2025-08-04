import pandas as pd
import numpy as np
from datetime import datetime

# Load 5-minute data
df = pd.read_csv("C:/Users/ks267/OneDrive/Desktop/Trading_bot/TradingView-Data/EURUSD_live_5min.csv", parse_dates=["datetime"])
df = df.drop_duplicates(subset=["datetime"])
df.sort_values("datetime", inplace=True)
df.reset_index(drop=True, inplace=True)

# Calculate ATR (14-period)
df["tr"] = df[["high", "low", "close"]].max(axis=1) - df[["high", "low", "close"]].min(axis=1)
df["atr"] = df["tr"].rolling(window=14).mean()

# Calculate RSI (14-period)
delta = df["close"].diff()
gain = np.where(delta > 0, delta, 0)
loss = np.where(delta < 0, -delta, 0)
avg_gain = pd.Series(gain).rolling(window=14).mean()
avg_loss = pd.Series(loss).rolling(window=14).mean()
rs = avg_gain / avg_loss
df["rsi"] = 100 - (100 / (1 + rs))

# RSI slope
df["rsi_slope"] = df["rsi"].diff()

# Candle body strength
df["body_size"] = abs(df["close"] - df["open"])
df["candle_strength"] = df["body_size"] > (df["high"] - df["low"]) * 0.5

# Session filter (optional)
df["hour"] = df["datetime"].dt.hour
df["valid_session"] = ~df["hour"].between(22, 2)

# Entry logic
df["valid_trade"] = (
    (df["atr"] > 0.0004) &
    (df["rsi_slope"] > 0.5) &
    (df["candle_strength"]) &
    (df["valid_session"])
)

# Annotate trades
df["entry_signal"] = df["valid_trade"].astype(int)

# Export filtered trades
df[df["entry_signal"] == 1].to_csv("EURUSD_5min_filtered_trades.csv", index=False)
print("Filtered trades exported to EURUSD_5min_filtered_trades.csv")