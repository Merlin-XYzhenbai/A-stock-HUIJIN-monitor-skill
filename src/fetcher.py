# -*- coding: utf-8 -*-
"""
Data fetcher module for fetching ETF data from Tushare API.
"""

import os
from datetime import datetime, timedelta
from typing import Optional
import pandas as pd
import tushare as ts

# Handle both direct import and indirect import
try:
    import src.config as config
except ModuleNotFoundError:
    import config


def get_pro_api():
    """Initialize and return Tushare Pro API."""
    token = config.TUSHARE_TOKEN or os.environ.get("TUSHARE_TOKEN", "")
    if not token:
        raise ValueError(
            "Tushare token not found. Please set TUSHARE_TOKEN environment variable "
            "or create config.json from config.json.example"
        )
    pro = ts.pro_api(token)
    return pro


def is_trade_date(date_str: str) -> bool:
    """Check if a date is a trading day."""
    pro = get_pro_api()
    df = pro.trade_cal(exchange='SSE', start_date=date_str, end_date=date_str)
    if df.empty:
        return False
    return df.iloc[0]['is_open'] == 1


def get_latest_trade_date() -> str:
    """Get the most recent trading date."""
    pro = get_pro_api()
    today = datetime.now().strftime('%Y%m%d')
    df = pro.trade_cal(exchange='SSE', start_date=(datetime.now() - timedelta(days=30)).strftime('%Y%m%d'), end_date=today)
    trading_dates = df[df['is_open'] == 1]['cal_date'].tolist()
    if trading_dates:
        return trading_dates[-1]
    return today


def fetch_daily_basic(ts_code: str, trade_date: Optional[str] = None) -> pd.DataFrame:
    """
    Fetch daily data for a single ETF using fund_daily API.

    Args:
        ts_code: ETF ticker code (e.g., '510300.SH')
        trade_date: Trade date in YYYYMMDD format. If None, uses latest trading day.

    Returns:
        DataFrame with columns: ts_code, trade_date, vol, amount, close, etc.
    """
    pro = get_pro_api()

    if trade_date is None:
        trade_date = get_latest_trade_date()

    df = pro.fund_daily(ts_code=ts_code, trade_date=trade_date)
    return df


def fetch_history(ts_code: str, days: int = 30) -> pd.DataFrame:
    """
    Fetch historical daily data for an ETF using fund_daily API.

    Args:
        ts_code: ETF ticker code (e.g., '510300.SH')
        days: Number of days to fetch

    Returns:
        DataFrame sorted by trade_date in descending order
    """
    pro = get_pro_api()

    end_date = get_latest_trade_date()
    start_date = (datetime.strptime(end_date, '%Y%m%d') - timedelta(days=days * 2)).strftime('%Y%m%d')

    df = pro.fund_daily(ts_code=ts_code, start_date=start_date, end_date=end_date)

    if not df.empty:
        df = df.sort_values('trade_date', ascending=False)

    return df


def fetch_all_etfs(
    ts_codes: Optional[list] = None,
    trade_date: Optional[str] = None
) -> pd.DataFrame:
    """
    Fetch daily data for all configured ETFs.

    Args:
        ts_codes: List of ETF codes. If None, uses all from config.
        trade_date: Trade date in YYYYMMDD format.

    Returns:
        Combined DataFrame with all ETF data
    """
    if ts_codes is None:
        ts_codes = list(config.ETF_LIST.keys())

    all_data = []

    for code in ts_codes:
        try:
            df = fetch_daily_basic(code, trade_date)
            if not df.empty:
                all_data.append(df)
        except Exception as e:
            print(f"Error fetching {code}: {e}")
            continue

    if all_data:
        return pd.concat(all_data, ignore_index=True)
    return pd.DataFrame()


def fetch_all_etfs_history(
    ts_codes: Optional[list] = None,
    days: int = 30
) -> dict:
    """
    Fetch historical data for all configured ETFs.

    Args:
        ts_codes: List of ETF codes. If None, uses all from config.
        days: Number of days to fetch

    Returns:
        Dictionary mapping ts_code to DataFrame
    """
    if ts_codes is None:
        ts_codes = list(config.ETF_LIST.keys())

    history_data = {}

    for code in ts_codes:
        try:
            df = fetch_history(code, days)
            if not df.empty:
                history_data[code] = df
        except Exception as e:
            print(f"Error fetching history for {code}: {e}")
            continue

    return history_data
