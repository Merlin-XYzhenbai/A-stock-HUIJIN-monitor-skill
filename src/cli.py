# -*- coding: utf-8 -*-
"""
CLI entry point for A-stock HUIJIN ETF Monitor.
"""

import argparse
import json
import sys

# Handle both direct import and indirect import
try:
    import src.reporter as reporter
    import src.analyzer as analyzer
    import src.config as config
except ModuleNotFoundError:
    import reporter
    import analyzer
    import config


def cmd_fetch(args):
    """Fetch and display raw data for ETFs."""
    ts_codes = args.codes if args.codes else None
    results = analyzer.analyze_all_etfs(ts_codes)

    if args.format == "json":
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for r in results:
            if r.get("success"):
                print(f"{r['ts_code']} {r['name']}: vol={r.get('volume', 0):.0f}, "
                      f"ma_vol={r.get('ma_volume', 0):.0f}, "
                      f"ratio={r.get('volume_ratio', 0):.2f}, "
                      f"anomaly={r.get('is_anomaly', False)}")
            else:
                print(f"{r['ts_code']}: {r.get('error', 'Unknown error')}")


def cmd_report(args):
    """Generate and display analysis report."""
    ts_codes = args.codes if args.codes else None
    ma_days = args.ma_days if args.ma_days else None
    threshold = args.threshold if args.threshold else None

    if args.format == "json":
        report = reporter.generate_json_report(ts_codes, ma_days, threshold)
        print(json.dumps(report, ensure_ascii=False, indent=2))
    elif args.format == "summary":
        print(reporter.generate_summary_text(ts_codes, ma_days, threshold))
    else:
        include_all = args.include_all
        print(reporter.generate_text_report(ts_codes, include_all, ma_days, threshold))


def cmd_list(args):
    """List all configured ETFs."""
    if args.category:
        etfs = {k: v for k, v in config.ETF_LIST.items() if v.get("category") == args.category}
    else:
        etfs = config.ETF_LIST

    for code, info in etfs.items():
        print(f"{code} | {info.get('name')} | {info.get('category')} | {info.get('holder')}")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="A股汇金ETF监控工具 - 监控汇金持仓ETF的成交量异动",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # fetch command
    fetch_parser = subparsers.add_parser("fetch", help="获取ETF数据")
    fetch_parser.add_argument(
        "--codes", nargs="+", help="指定ETF代码列表 (如 510300.SH 510500.SH)"
    )
    fetch_parser.add_argument(
        "--format", choices=["text", "json"], default="text", help="输出格式"
    )
    fetch_parser.set_defaults(func=cmd_fetch)

    # report command
    report_parser = subparsers.add_parser("report", help="生成异动报告")
    report_parser.add_argument(
        "--codes", nargs="+", help="指定ETF代码列表"
    )
    report_parser.add_argument(
        "--format", choices=["text", "json", "summary"], default="text", help="输出格式"
    )
    report_parser.add_argument(
        "--all", dest="include_all", action="store_true",
        help="包含所有标的，默认只显示异动标的"
    )
    report_parser.add_argument(
        "--ma-days", type=int, help="移动平均天数 (默认25)"
    )
    report_parser.add_argument(
        "--threshold", type=float, help="异动阈值倍数 (默认1.25)"
    )
    report_parser.set_defaults(func=cmd_report)

    # list command
    list_parser = subparsers.add_parser("list", help="列出所有ETF")
    list_parser.add_argument(
        "--category", choices=["宽基", "行业"], help="按类别筛选"
    )
    list_parser.set_defaults(func=cmd_list)

    args = parser.parse_args()

    if args.command is None:
        parser.print_help()
        return

    try:
        args.func(args)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
