# src/analysis.py
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.dates import DateFormatter
import os

TMP_DIR = os.path.join(os.path.dirname(__file__), "..", "tmp")

def ensure_tmp():
    os.makedirs(TMP_DIR, exist_ok=True)

def compute_basic_metrics(df: pd.DataFrame):
    s = df.copy()
    s['adj_close'] = s['Close']
    s['return_1d'] = s['adj_close'].pct_change()
    metrics = {}
    metrics['latest_price'] = float(s['adj_close'].iloc[-1])
    metrics['1d_return'] = float(s['return_1d'].iloc[-1] if not s['return_1d'].isna().all() else 0)
    metrics['avg_vol_30d'] = float(s['Volume'].tail(30).mean() if len(s)>=1 else 0)
    metrics['volatility_30d'] = float(s['return_1d'].dropna().rolling(window=30).std().iloc[-1] if len(s)>30 else s['return_1d'].std())
    metrics['max_drawdown'] = float(_max_drawdown(s['adj_close']))
    metrics['cagr'] = float(_cagr(s['adj_close']))
    return metrics

def _max_drawdown(series):
    roll_max = series.cummax()
    drawdown = (series - roll_max) / roll_max
    return drawdown.min()

def _cagr(series):
    n = len(series)
    if n < 2: return 0.0
    start = series.iloc[0]
    end = series.iloc[-1]
    years = n / 252.0
    if start <= 0 or years <= 0: return 0.0
    return (end / start) ** (1/years) - 1

def plot_price_with_sma(df: pd.DataFrame, ticker: str, window1=20, window2=50):
    ensure_tmp()
    df_plot = df.copy()
    df_plot['date'] = pd.to_datetime(df_plot['date'])
    df_plot['sma1'] = df_plot['Close'].rolling(window=window1).mean()
    df_plot['sma2'] = df_plot['Close'].rolling(window=window2).mean()

    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(df_plot['date'], df_plot['Close'], label='Close')
    ax.plot(df_plot['date'], df_plot['sma1'], label=f'SMA {window1}')
    ax.plot(df_plot['date'], df_plot['sma2'], label=f'SMA {window2}')
    ax.set_title(f"{ticker} Price & SMAs")
    ax.legend()
    ax.xaxis.set_major_formatter(DateFormatter('%Y-%m'))
    plt.tight_layout()
    fname = os.path.join(TMP_DIR, f"{ticker}_price_sma.png")
    fig.savefig(fname)
    plt.close(fig)
    return fname

def plot_volume(df: pd.DataFrame, ticker: str):
    ensure_tmp()
    df_plot = df.copy()
    df_plot['date'] = pd.to_datetime(df_plot['date'])

    fig, ax = plt.subplots(figsize=(10, 2.5))
    ax.bar(df_plot['date'], df_plot['Volume'])
    ax.set_title(f"{ticker} Volume")
    ax.xaxis.set_major_formatter(DateFormatter('%Y-%m'))
    plt.tight_layout()
    fname = os.path.join(TMP_DIR, f"{ticker}_volume.png")
    fig.savefig(fname)
    plt.close(fig)
    return fname
