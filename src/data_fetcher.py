# src/data_fetcher.py
import yfinance as yf
import pandas as pd

def fetch_history(ticker: str, start: str = "2018-01-01", end: str = None):
    ticker_obj = yf.Ticker(ticker)
    hist = ticker_obj.history(start=start, end=end, auto_adjust=False)
    hist.index = pd.to_datetime(hist.index).date
    hist = hist.rename_axis("date").reset_index()
    hist['ticker'] = ticker.upper()
    return hist

def fetch_basic_info(ticker: str):
    t = yf.Ticker(ticker)
    info = {}
    try:
        info = t.info
    except Exception:
        info = {}
    keys = ["longName","sector","industry","marketCap","forwardPE","trailingPE","dividendYield","beta","website"]
    result = {k: info.get(k, None) for k in keys}
    return result
