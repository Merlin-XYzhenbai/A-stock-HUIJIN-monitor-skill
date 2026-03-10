# -*- coding: utf-8 -*-
"""
Configuration for A-stock HUIJIN ETF Monitor
"""

import os
import json
from pathlib import Path

# Base paths
BASE_DIR = Path(__file__).parent.parent


def load_config():
    """Load configuration from config.json"""
    config_file = BASE_DIR / "config.json"
    if config_file.exists():
        with open(config_file, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


_config = load_config()

# Tushare token - load from config.json, then environment variable
TUSHARE_TOKEN = _config.get("tushare_token", "") or os.environ.get("TUSHARE_TOKEN", "")

# Analysis parameters - load from config.json, use defaults if not present
ANALYSIS_PARAMS = {
    "ma_days": _config.get("ma_days", 25),
    "volume_threshold": _config.get("volume_threshold", 1.25),
}

# ETF Configuration
ETF_LIST = {
    # Core Broad Market ETFs (宽基ETF)
    "510300.SH": {
        "name": "华泰柏瑞沪深300ETF",
        "category": "宽基",
        "holder": "汇金投资+汇金资管",
    },
    "510310.SH": {
        "name": "易方达沪深300ETF",
        "category": "宽基",
        "holder": "汇金投资+汇金资管",
    },
    "510330.SH": {
        "name": "华夏沪深300ETF",
        "category": "宽基",
        "holder": "汇金投资+汇金资管",
    },
    "159919.SZ": {
        "name": "嘉实沪深300ETF",
        "category": "宽基",
        "holder": "汇金投资+汇金资管",
    },
    "510050.SH": {
        "name": "华夏上证50ETF",
        "category": "宽基",
        "holder": "汇金投资+汇金资管",
    },
    "510100.SH": {
        "name": "易方达上证50ETF",
        "category": "宽基",
        "holder": "汇金投资",
    },
    "510500.SH": {
        "name": "南方中证500ETF",
        "category": "宽基",
        "holder": "汇金资管",
    },
    "159922.SZ": {
        "name": "嘉实中证500ETF",
        "category": "宽基",
        "holder": "汇金投资",
    },
    "512100.SH": {
        "name": "南方中证1000ETF",
        "category": "宽基",
        "holder": "汇金资管",
    },
    "159845.SZ": {
        "name": "华夏中证1000ETF",
        "category": "宽基",
        "holder": "汇金资管",
    },
    "159915.SZ": {
        "name": "易方达创业板ETF",
        "category": "宽基",
        "holder": "汇金资管",
    },
    "159977.SZ": {
        "name": "天弘创业板ETF",
        "category": "宽基",
        "holder": "汇金投资",
    },
    # Industry/Theme ETFs (行业/主题ETF)
    "510230.SH": {
        "name": "国泰上证180金融ETF",
        "category": "行业",
        "holder": "汇金投资",
        "sector": "金融",
    },
    "513050.SH": {
        "name": "易方达中概互联网ETF",
        "category": "行业",
        "holder": "易方达汇金资管",
        "sector": "海外中概",
    },
    "159605.SZ": {
        "name": "广发中概互联ETF",
        "category": "行业",
        "holder": "易方达汇金资管",
        "sector": "海外中概",
    },
    "159901.SZ": {
        "name": "易方达深证100ETF",
        "category": "行业",
        "holder": "易方达汇金资管",
        "sector": "深市蓝筹",
    },
    "512690.SH": {
        "name": "鹏华酒ETF",
        "category": "行业",
        "holder": "易方达汇金资管",
        "sector": "白酒",
    },
    "512660.SH": {
        "name": "国泰军工ETF",
        "category": "行业",
        "holder": "易方达汇金资管",
        "sector": "军工",
    },
    "515050.SH": {
        "name": "华夏5G通信ETF",
        "category": "行业",
        "holder": "易方达汇金资管",
        "sector": "通信",
    },
    "512400.SH": {
        "name": "南方有色金属ETF",
        "category": "行业",
        "holder": "易方达汇金资管",
        "sector": "有色",
    },
    "512170.SH": {
        "name": "华宝中证医疗ETF",
        "category": "行业",
        "holder": "华夏汇金资管",
        "sector": "医药",
    },
    "515260.SH": {
        "name": "华宝中证电子50ETF",
        "category": "行业",
        "holder": "华夏汇金资管",
        "sector": "电子",
    },
    "560050.SH": {
        "name": "汇添富MSCI中国A50ETF",
        "category": "行业",
        "holder": "汇金资管",
        "sector": "互联互通",
    },
    "159800.SZ": {
        "name": "汇添富中证800ETF",
        "category": "行业",
        "holder": "汇金资管",
        "sector": "宽基补充",
    },
}

# Cache settings
CACHE_DIR = BASE_DIR / ".cache"
CACHE_TTL_HOURS = 4
