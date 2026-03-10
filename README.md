# A股汇金ETF监控工具

## 简介

本工具用于监控中国A股市场汇金持仓ETF的成交量异动情况。当ETF今日成交量超过25日平均成交量的125%时，标记为异动并重点提醒。

## 特性

- **数据源**: Tushare Pro API
- **监控标的**: 24只汇金持仓ETF（12只宽基 + 12只行业/主题）
- **异动检测**: 基于成交量25日移动平均线
- **双入口**: CLI命令行 + Streamlit图形界面

## 快速开始

### 1. 创建虚拟环境并安装依赖

```bash
cd A-stock-HUIJIN-monitor-skill

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境 (Windows)
venv\Scripts\activate

# 激活虚拟环境 (Linux/Mac)
# source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置Tushare Token

方式一：设置环境变量
```bash
export TUSHARE_TOKEN="你的token"
```

方式二：复制示例配置文件
```bash
cp config.json.example config.json
```

然后编辑根目录下的 `config.json`，填入你自己的 `tushare_token`。`config.json` 已被 `.gitignore` 忽略，不会上传到 Git。

### 3. 运行

#### CLI模式
```bash
# 查看所有ETF
python run_cli.py list

# 获取异动报告（文本）
python run_cli.py report

# 获取JSON格式（AI友好）
python run_cli.py report --format json

# 获取简洁摘要
python run_cli.py report --format summary
```

#### GUI模式
```bash
python run_gui.py
```
然后在浏览器打开 http://localhost:8501

## 监控的ETF列表

### 核心宽基ETF（12只）

| 代码 | 名称 | 持仓主体 |
|------|------|----------|
| 510300.SH | 华泰柏瑞沪深300ETF | 汇金投资+汇金资管 |
| 510310.SH | 易方达沪深300ETF | 汇金投资+汇金资管 |
| 510330.SH | 华夏沪深300ETF | 汇金投资+汇金资管 |
| 159919.SZ | 嘉实沪深300ETF | 汇金投资+汇金资管 |
| 510050.SH | 华夏上证50ETF | 汇金投资+汇金资管 |
| 510100.SH | 易方达上证50ETF | 汇金投资 |
| 510500.SH | 南方中证500ETF | 汇金资管 |
| 159922.SZ | 嘉实中证500ETF | 汇金投资 |
| 512100.SH | 南方中证1000ETF | 汇金资管 |
| 159845.SZ | 华夏中证1000ETF | 汇金资管 |
| 159915.SZ | 易方达创业板ETF | 汇金资管 |
| 159977.SZ | 天弘创业板ETF | 汇金投资 |

### 行业/主题ETF（12只）

| 代码 | 名称 | 投资方向 |
|------|------|----------|
| 510230.SH | 国泰上证180金融ETF | 金融 |
| 513050.SH | 易方达中概互联网ETF | 海外中概 |
| 159605.SZ | 广发中概互联ETF | 海外中概 |
| 159901.SZ | 易方达深证100ETF | 深市蓝筹 |
| 512690.SH | 鹏华酒ETF | 白酒 |
| 512660.SH | 国泰军工ETF | 军工 |
| 515050.SH | 华夏5G通信ETF | 通信 |
| 512400.SH | 南方有色金属ETF | 有色 |
| 512170.SH | 华宝中证医疗ETF | 医药 |
| 515260.SH | 华宝中证电子50ETF | 电子 |
| 560050.SH | 汇添富MSCI中国A50ETF | 互联互通 |
| 159800.SZ | 汇添富中证800ETF | 宽基补充 |

## CLI命令详解

| 命令 | 说明 |
|------|------|
| `python run_cli.py list` | 列出所有配置的ETF |
| `python run_cli.py list --category 宽基` | 只列出宽基ETF |
| `python run_cli.py fetch` | 获取今日ETF数据 |
| `python run_cli.py fetch --format json` | JSON格式输出 |
| `python run_cli.py report` | 生成异动报告（默认只显示异动） |
| `python run_cli.py report --all` | 显示所有标的 |
| `python run_cli.py report --format json` | JSON格式 |
| `python run_cli.py report --format summary` | 简洁摘要 |
| `python run_cli.py report --codes 510300.SH 510500.SH` | 只分析指定ETF |
| `python run_cli.py report --ma-days 20` | 自定义MA天数 |
| `python run_cli.py report --threshold 1.5` | 自定义异动阈值 |

## 配置说明

编辑 `config.json` 或设置环境变量可以修改：

- `config.json` / `TUSHARE_TOKEN`: Tushare API Token
- `ETF_LIST`: 监控的ETF列表
- `ANALYSIS_PARAMS`: 分析参数
  - `ma_days`: 移动平均天数（默认25）
  - `volume_threshold`: 异动阈值倍数（默认1.25）

## 异动判定逻辑

当 `今日成交量 > 25日平均成交量 × 1.25` 时，标记为异动。

## 依赖

- Python 3.8+
- tushare >= 1.4.0
- pandas >= 2.0.0
- streamlit >= 1.30.0

## 目录结构

```
A-stock-HUIJIN-monitor-skill/
├── .cursor/
│   └── skills/
│       └── china-stock-monitor/
│           └── SKILL.md          # Cursor Skill文件
├── src/
│   ├── __init__.py
│   ├── config.py                 # 配置
│   ├── fetcher.py                # 数据获取
│   ├── analyzer.py               # 分析逻辑
│   ├── reporter.py               # 报告生成
│   ├── cli.py                    # CLI入口
│   └── gui.py                    # GUI入口
├── tests/
│   ├── __init__.py
│   └── test_analyzer.py
├── run_cli.py                    # CLI快捷入口
├── run_gui.py                    # GUI快捷入口
├── requirements.txt
├── README.md
└── ACCEPTANCE.md                 # 验收指南
```
