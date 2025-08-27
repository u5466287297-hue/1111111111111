import yfinance as yf
import pandas as pd
import numpy as np
import time
from fastapi import FastAPI
import uvicorn
from threading import Thread

app = FastAPI()

symbols = {
    "EURUSD": "EURUSD=X",
    "GBPUSD": "GBPUSD=X",
    "USDJPY": "USDJPY=X",
    "XAUUSD": "XAUUSD=X"
}

signals = []

def compute_indicators(df):
    # EMA200
    df["EMA200"] = df["Close"].ewm(span=200).mean()
    # RSI14
    delta = df["Close"].diff()
    up, down = delta.clip(lower=0), -1*delta.clip(upper=0)
    roll_up = up.rolling(14).mean()
    roll_down = down.rolling(14).mean()
    RS = roll_up / roll_down
    df["RSI"] = 100.0 - (100.0 / (1.0 + RS))
    # ATR14
    df["H-L"] = df["High"] - df["Low"]
    df["H-C"] = (df["High"] - df["Close"].shift()).abs()
    df["L-C"] = (df["Low"] - df["Close"].shift()).abs()
    df["TR"] = df[["H-L","H-C","L-C"]].max(axis=1)
    df["ATR"] = df["TR"].rolling(14).mean()
    return df

def check_signals(symbol, df):
    last = df.iloc[-1]
    prev = df.iloc[-2]
    sigs = []
    # Engulfing bullish
    bullish = prev["Close"] < prev["Open"] and last["Close"] > last["Open"] and last["Close"] > prev["Open"]
    bearish = prev["Close"] > prev["Open"] and last["Close"] < last["Open"] and last["Close"] < prev["Open"]
    strong_body = abs(last["Close"] - last["Open"]) > 0.5*last["ATR"]
    if bullish and strong_body and last["Close"] > last["EMA200"] and last["RSI"] < 50:
        sigs.append({"symbol": symbol, "dir": "BUY", "price": float(last["Close"]),
                    "sl": float(last["Close"] - last["ATR"]), "tp": float(last["Close"] + 2*last["ATR"]),
                    "time": int(time.time())})
    if bearish and strong_body and last["Close"] < last["EMA200"] and last["RSI"] > 50:
        sigs.append({"symbol": symbol, "dir": "SELL", "price": float(last["Close"]),
                    "sl": float(last["Close"] + last["ATR"]), "tp": float(last["Close"] - 2*last["ATR"]),
                    "time": int(time.time())})
    return sigs

def fetch_data_loop():
    global signals
    while True:
        new_signals = []
        for sym, ysym in symbols.items():
            df = yf.download(ysym, interval="1m", period="1d")
            df = compute_indicators(df.dropna())
            sigs = check_signals(sym, df)
            new_signals.extend(sigs)
        if new_signals:
            signals.extend(new_signals)
        time.sleep(60)

@app.on_event("startup")
def start_fetch():
    Thread(target=fetch_data_loop, daemon=True).start()

@app.get("/signals")
def get_signals():
    return signals

@app.get("/signals/{symbol}")
def get_symbol_signals(symbol: str):
    return [s for s in signals if s["symbol"] == symbol.upper()]

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000)
