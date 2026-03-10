# -*- coding: utf-8 -*-
"""
Reporter module for generating reports from analysis results.
"""

from datetime import datetime
from typing import List, Optional

# Handle both direct import and indirect import
try:
    import src.analyzer as analyzer
    import src.config as config
except ModuleNotFoundError:
    import analyzer
    import config


def format_volume(vol: float) -> str:
    """Format volume with appropriate units."""
    if vol >= 100000000:
        return f"{vol / 100000000:.2f}亿"
    elif vol >= 10000:
        return f"{vol / 10000:.2f}万"
    return f"{vol:.0f}"


def format_amount(amount: float) -> str:
    """Format amount with appropriate units (in thousand yuan)."""
    if amount >= 10000000:
        return f"{amount / 10000000:.2f}千亿"
    elif amount >= 1000000:
        return f"{amount / 1000000:.2f}百亿"
    elif amount >= 10000:
        return f"{amount / 10000:.2f}亿"
    return f"{amount / 1000:.2f}千万"


def format_ratio(ratio: float) -> str:
    """Format volume ratio as percentage."""
    return f"{ratio * 100:.1f}%"


def generate_text_report(
    ts_codes: Optional[List[str]] = None,
    include_all: bool = False,
    ma_days: Optional[int] = None,
    volume_threshold: Optional[float] = None
) -> str:
    """
    Generate text-based report for CLI output.

    Args:
        ts_codes: List of ETF codes to analyze
        include_all: If True, include all ETFs. If False, only anomalies.
        ma_days: Days for moving average
        volume_threshold: Threshold multiplier

    Returns:
        Markdown-formatted report string
    """
    results = analyzer.analyze_all_etfs(ts_codes, ma_days, volume_threshold)
    summary = analyzer.get_summary(results)

    successful = [r for r in results if r.get("success")]
    anomalies = [r for r in successful if r.get("is_anomaly")]

    report_lines = []
    report_lines.append("# A股汇金ETF监控日报")
    report_lines.append("")
    report_lines.append(f"**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    report_lines.append(f"**交易日期**: {successful[0].get('trade_date', 'N/A') if successful else 'N/A'}")

    # 异动判定条件说明
    ma_days_used = ma_days or config.ANALYSIS_PARAMS["ma_days"]
    threshold_used = volume_threshold or config.ANALYSIS_PARAMS["volume_threshold"]
    report_lines.append("")
    report_lines.append("## 判定条件")
    report_lines.append("")
    report_lines.append(f"- MA天数: {ma_days_used}日")
    report_lines.append(f"- 异动阈值: 成交量 > {threshold_used} × {ma_days_used}日均量")
    report_lines.append(f"- 量比 = 今日成交量 / {ma_days_used}日均量")
    report_lines.append("")

    # Summary section
    report_lines.append("## 概要")
    report_lines.append("")
    report_lines.append(f"- 监控标的总数: {summary['total_etfs']}")
    report_lines.append(f"- 成功获取数据: {summary['analyzed']}")
    report_lines.append(f"- 异动标的数量: {summary['anomalies']}")
    report_lines.append(f"- 总成交量: {format_volume(summary['total_volume'])}")
    report_lines.append(f"- 总成交额: {format_amount(summary['total_amount'])}")
    report_lines.append("")

    if include_all:
        report_lines.append("## 全部标的")
        report_lines.append("")
        report_lines.append("| 代码 | 名称 | 类别 | 收盘价 | 成交量 | 25日均量 | 量比 | 异动 |")
        report_lines.append("|------|------|------|--------|--------|----------|------|------|")

        for r in successful:
            anomaly_mark = "**异动**" if r.get("is_anomaly") else ""
            report_lines.append(
                f"| {r['ts_code']} | {r['name']} | {r.get('category', '')} | "
                f"{r.get('close', 0):.3f} | {format_volume(r.get('volume', 0))} | "
                f"{format_volume(r.get('ma_volume', 0))} | "
                f"{format_ratio(r.get('volume_ratio', 0))} | {anomaly_mark} |"
            )
    else:
        # Only anomalies
        if anomalies:
            report_lines.append("## 异动标的 (重点提醒)")
            report_lines.append("")
            report_lines.append("| 代码 | 名称 | 类别 | 收盘价 | 成交量 | 25日均量 | 量比 |")
            report_lines.append("|------|------|------|--------|--------|----------|------|")

            for r in anomalies:
                report_lines.append(
                    f"| {r['ts_code']} | **{r['name']}** | {r.get('category', '')} | "
                    f"{r.get('close', 0):.3f} | **{format_volume(r.get('volume', 0))}** | "
                    f"{format_volume(r.get('ma_volume', 0))} | "
                    f"**{format_ratio(r.get('volume_ratio', 0))}** |"
                )
        else:
            report_lines.append("## 异动标的")
            report_lines.append("")
            report_lines.append("*今日无异动标的*")

    report_lines.append("")
    report_lines.append("---")
    report_lines.append("*数据来源: Tushare Pro*")

    return "\n".join(report_lines)


def generate_json_report(
    ts_codes: Optional[List[str]] = None,
    ma_days: Optional[int] = None,
    volume_threshold: Optional[float] = None
) -> dict:
    """
    Generate JSON report for AI-friendly consumption.

    Args:
        ts_codes: List of ETF codes to analyze
        ma_days: Days for moving average
        volume_threshold: Threshold multiplier

    Returns:
        Dictionary with report data
    """
    results = analyzer.analyze_all_etfs(ts_codes, ma_days, volume_threshold)
    summary = analyzer.get_summary(results)

    successful = [r for r in results if r.get("success")]
    anomalies = [r for r in successful if r.get("is_anomaly")]

    # Convert numpy types to native Python types for JSON serialization
    def convert_to_native(obj):
        """Convert numpy types to native Python types."""
        import numpy as np
        if isinstance(obj, np.bool_):
            return bool(obj)
        elif isinstance(obj, np.integer):
            return int(obj)
        elif isinstance(obj, np.floating):
            return float(obj)
        elif isinstance(obj, dict):
            return {k: convert_to_native(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [convert_to_native(item) for item in obj]
        return obj

    results_converted = convert_to_native(results)
    anomalies_converted = convert_to_native(anomalies)

    return {
        "generated_at": datetime.now().isoformat(),
        "trade_date": successful[0].get('trade_date', '') if successful else '',
        "analysis_params": {
            "ma_days": ma_days or config.ANALYSIS_PARAMS["ma_days"],
            "volume_threshold": volume_threshold or config.ANALYSIS_PARAMS["volume_threshold"],
        },
        "summary": convert_to_native(summary),
        "results": results_converted,
        "anomalies": anomalies_converted,
    }


def generate_summary_text(
    ts_codes: Optional[List[str]] = None,
    ma_days: Optional[int] = None,
    volume_threshold: Optional[float] = None
) -> str:
    """
    Generate a brief summary text for quick consumption.

    Args:
        ts_codes: List of ETF codes to analyze
        ma_days: Days for moving average
        volume_threshold: Threshold multiplier

    Returns:
        Brief summary string
    """
    results = analyzer.analyze_all_etfs(ts_codes, ma_days, volume_threshold)
    summary = analyzer.get_summary(results)

    anomalies = [r for r in results if r.get("success") and r.get("is_anomaly")]

    # 异动判定条件
    ma_days_used = ma_days or config.ANALYSIS_PARAMS["ma_days"]
    threshold_used = volume_threshold or config.ANALYSIS_PARAMS["volume_threshold"]

    lines = []
    lines.append(f"日期: {results[0].get('trade_date', 'N/A') if results else 'N/A'}")
    lines.append(f"判定条件: MA{ma_days_used}日, 阈值{threshold_used}x")
    lines.append(f"异动标的: {summary['anomalies']}/{summary['analyzed']}")

    if anomalies:
        lines.append("异动列表:")
        for r in anomalies:
            lines.append(
                f"  - {r['name']} ({r['ts_code']}): "
                f"量比 {format_ratio(r.get('volume_ratio', 0))}"
            )
    else:
        lines.append("今日无异动")

    return "\n".join(lines)
