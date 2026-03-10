# -*- coding: utf-8 -*-
"""
Analyzer module for analyzing ETF volume anomalies.
"""

from typing import Optional
import pandas as pd

# Handle both direct import and indirect import
try:
    import src.config as config
    import src.fetcher as fetcher
except ModuleNotFoundError:
    import config
    import fetcher


def calculate_ma_volume(history_df: pd.DataFrame, ma_days: int = 25) -> float:
    """
    Calculate moving average volume from historical data.

    Args:
        history_df: DataFrame with trade_date and vol columns, sorted descending
        ma_days: Number of days for moving average

    Returns:
        Average volume over the specified period
    """
    if history_df.empty or len(history_df) < 5:
        return 0.0

    recent_data = history_df.head(ma_days)
    return recent_data['vol'].mean()


def analyze_etf(
    ts_code: str,
    ma_days: Optional[int] = None,
    volume_threshold: Optional[float] = None
) -> dict:
    """
    Analyze a single ETF for volume anomaly.

    Args:
        ts_code: ETF ticker code
        ma_days: Days for moving average (default from config)
        volume_threshold: Threshold multiplier (default from config)

    Returns:
        Dictionary with analysis results
    """
    if ma_days is None:
        ma_days = config.ANALYSIS_PARAMS["ma_days"]
    if volume_threshold is None:
        volume_threshold = config.ANALYSIS_PARAMS["volume_threshold"]

    etf_info = config.ETF_LIST.get(ts_code, {})
    etf_name = etf_info.get("name", ts_code)

    history = fetcher.fetch_history(ts_code, days=ma_days * 2)

    if history.empty:
        return {
            "ts_code": ts_code,
            "name": etf_name,
            "success": False,
            "error": "No data available",
        }

    latest = history.iloc[0]
    ma_volume = calculate_ma_volume(history, ma_days)
    current_volume = latest['vol']

    is_anomaly = current_volume > (ma_volume * volume_threshold)
    volume_ratio = current_volume / ma_volume if ma_volume > 0 else 0

    return {
        "ts_code": ts_code,
        "name": etf_name,
        "category": etf_info.get("category", "未知"),
        "holder": etf_info.get("holder", ""),
        "sector": etf_info.get("sector", ""),
        "trade_date": str(latest['trade_date']),
        "close": latest.get('close', 0),
        "volume": current_volume,
        "amount": latest.get('amount', 0),
        "ma_volume": ma_volume,
        "volume_ratio": volume_ratio,
        "is_anomaly": is_anomaly,
        "success": True,
    }


def analyze_all_etfs(
    ts_codes: Optional[list] = None,
    ma_days: Optional[int] = None,
    volume_threshold: Optional[float] = None
) -> list:
    """
    Analyze all configured ETFs for volume anomalies.

    Args:
        ts_codes: List of ETF codes. If None, uses all from config.
        ma_days: Days for moving average
        volume_threshold: Threshold multiplier

    Returns:
        List of analysis results
    """
    if ts_codes is None:
        ts_codes = list(config.ETF_LIST.keys())

    results = []
    for code in ts_codes:
        result = analyze_etf(code, ma_days, volume_threshold)
        results.append(result)

    return results


def get_anomalies(
    ts_codes: Optional[list] = None,
    ma_days: Optional[int] = None,
    volume_threshold: Optional[float] = None
) -> list:
    """
    Get only ETFs with volume anomalies.

    Args:
        ts_codes: List of ETF codes
        ma_days: Days for moving average
        volume_threshold: Threshold multiplier

    Returns:
        List of anomaly results
    """
    results = analyze_all_etfs(ts_codes, ma_days, volume_threshold)
    return [r for r in results if r.get("success") and r.get("is_anomaly")]


def get_summary(results: list) -> dict:
    """
    Generate summary statistics from analysis results.

    Args:
        results: List of analysis results

    Returns:
        Dictionary with summary statistics
    """
    successful = [r for r in results if r.get("success")]
    anomalies = [r for r in successful if r.get("is_anomaly")]

    total_volume = sum(r.get('volume', 0) for r in successful)
    total_amount = sum(r.get('amount', 0) for r in successful)

    return {
        "total_etfs": len(config.ETF_LIST),
        "analyzed": len(successful),
        "anomalies": len(anomalies),
        "total_volume": total_volume,
        "total_amount": total_amount,
        "anomaly_list": [r['ts_code'] for r in anomalies],
    }
