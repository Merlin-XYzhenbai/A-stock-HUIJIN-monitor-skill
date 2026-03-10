# -*- coding: utf-8 -*-
"""
Streamlit GUI for A-stock HUIJIN ETF Monitor.
"""

import streamlit as st
from datetime import datetime

# Handle both direct run (src/gui.py) and indirect run (run_gui.py)
try:
    import src.analyzer as analyzer
    import src.reporter as reporter
    import src.config as config
except ModuleNotFoundError:
    # Fallback for when run as __main__ from src directory
    import analyzer
    import reporter
    import config


def format_volume(vol: float) -> str:
    """Format volume with appropriate units."""
    if vol >= 100000000:
        return f"{vol / 100000000:.2f}亿"
    elif vol >= 10000:
        return f"{vol / 10000:.2f}万"
    return f"{vol:.0f}"


def format_ratio(ratio: float) -> str:
    """Format volume ratio as percentage."""
    return f"{ratio * 100:.1f}%"


def main():
    """Main Streamlit app."""
    st.set_page_config(
        page_title="A股汇金ETF监控",
        page_icon="📈",
        layout="wide",
    )

    st.title("📈 A股汇金ETF监控面板")
    st.markdown("监控汇金持仓ETF的成交量异动")

    # Status bar - show current configuration
    status_info = f"""
    **配置**: MA{config.ANALYSIS_PARAMS['ma_days']}日 | 阈值 {config.ANALYSIS_PARAMS['volume_threshold']}x | 监控 {len(config.ETF_LIST)} 只ETF
    """
    st.info(status_info)

    # Sidebar settings
    st.sidebar.header("设置")

    category_filter = st.sidebar.selectbox(
        "ETF类别",
        ["全部", "宽基", "行业"]
    )

    ma_days = st.sidebar.slider(
        "MA天数",
        min_value=5,
        max_value=60,
        value=config.ANALYSIS_PARAMS["ma_days"],
    )

    threshold = st.sidebar.slider(
        "异动阈值",
        min_value=1.0,
        max_value=2.0,
        value=config.ANALYSIS_PARAMS["volume_threshold"],
        step=0.05,
    )

    show_all = st.sidebar.checkbox("显示全部标的", value=False)

    # Filter ETFs based on category
    if category_filter == "全部":
        ts_codes = None
    elif category_filter == "宽基":
        ts_codes = [k for k, v in config.ETF_LIST.items() if v.get("category") == "宽基"]
    else:
        ts_codes = [k for k, v in config.ETF_LIST.items() if v.get("category") == "行业"]

    # Data loading status
    with st.spinner("正在获取数据..."):
        # Fetch and analyze data
        results = analyzer.analyze_all_etfs(ts_codes, ma_days, threshold)

    # Show last update time
    current_time = datetime.now().strftime("%H:%M:%S")
    st.caption(f"🕐 最后更新: {current_time}")

    successful = [r for r in results if r.get("success")]
    anomalies = [r for r in successful if r.get("is_anomaly")]

    # Display summary
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("监控标的", len(config.ETF_LIST))

    with col2:
        st.metric("成功获取", len(successful))

    with col3:
        st.metric("异动标的", len(anomalies), delta_color="inverse")

    with col4:
        if successful:
            total_vol = sum(r.get('volume', 0) for r in successful)
            st.metric("总成交量", format_volume(total_vol))

    st.divider()

    # Display anomalies (highlighted)
    if anomalies:
        st.subheader(f"🚨 异动标的 ({len(anomalies)})")

        anomaly_data = []
        for r in anomalies:
            anomaly_data.append({
                "代码": r['ts_code'],
                "名称": r['name'],
                "类别": r.get('category', ''),
                "收盘价": f"{r.get('close', 0):.3f}",
                "成交量": format_volume(r.get('volume', 0)),
                "25日均量": format_volume(r.get('ma_volume', 0)),
                "量比": format_ratio(r.get('volume_ratio', 0)),
            })

        st.dataframe(
            anomaly_data,
            width='stretch',
            hide_index=True,
        )
        st.divider()

    # Display all ETFs
    display_data = []
    for r in successful:
        display_data.append({
            "代码": r['ts_code'],
            "名称": r['name'],
            "类别": r.get('category', ''),
            "收盘价": f"{r.get('close', 0):.3f}",
            "成交量": format_volume(r.get('volume', 0)),
            "25日均量": format_volume(r.get('ma_volume', 0)),
            "量比": format_ratio(r.get('volume_ratio', 0)),
            "异动": "🚨" if r.get('is_anomaly') else "",
        })

    if show_all:
        st.subheader(f"全部标的 ({len(successful)})")
    else:
        st.subheader(f"正常标的 ({len(successful) - len(anomalies)})")

    st.dataframe(
        display_data,
        width='stretch',
        hide_index=True,
    )

    # Footer
    st.divider()
    if successful:
        st.caption(
            f"数据来源: Tushare Pro | "
            f"交易日期: {successful[0].get('trade_date', 'N/A')} | "
            f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        )


if __name__ == "__main__":
    main()
