import yfinance as yf
import pandas_ta as ta
import requests
import pandas as pd

# Configuration
SYMBOL = "RELIANCE.NS" # Example for NSE (India), or "AAPL" for US
TELEGRAM_TOKEN = "YOUR_BOT_TOKEN"
CHAT_ID = "YOUR_CHAT_ID"

def send_telegram(message):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage?chat_id={CHAT_ID}&text={message}"
    requests.get(url)

def check_strategy():
    # 1. Get 3-minute data (Fetch enough rows for 33 EMA)
    df = yf.download(SYMBOL, interval="3m", period="1d")
    
    if df.empty: return

    # 2. Calculate Indicators
    df['EMA_33_H'] = ta.ema(df['High'], length=33)
    df['EMA_33_L'] = ta.ema(df['Low'], length=33)
    df['RSI'] = ta.rsi(df['Close'], length=14)
    
    # VWAP calculation (requires cumulative volume/price)
    # vwap() usually returns a Series
    df['VWAP'] = ta.vwap(df.High, df.Low, df.Close, df.Volume)

    # 3. Get the most recent completed candle
    latest = df.iloc[-1]
    
    # 4. Your 3 Conditions
    cond1 = (latest['Close'] < latest['EMA_33_H']) and (latest['Close'] < latest['EMA_33_L'])
    cond2 = (latest['Close'] < latest['VWAP'])
    cond3 = (latest['RSI'] < 45)

    if cond1 and cond2 and cond3:
        msg = f"🚨 ALERT: {SYMBOL}\nPrice: {latest['Close']:.2f}\nRSI: {latest['RSI']:.1f}\nStatus: Bearish Setup Detected"
        send_telegram(msg)

if __name__ == "__main__":
    check_strategy()