# 验收指南

本文档描述了 A股汇金ETF监控工具 的验收方法和期望目标。

## 验收环境要求

- Python 3.8+
- Windows/macOS/Linux
- Tushare Pro 账号和有效 Token
- 网络连接（用于访问 Tushare API）

## 验收前准备

### 1. 创建虚拟环境（推荐）

```bash
cd A-stock-HUIJIN-monitor-skill

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate

# Linux/Mac:
# source venv/bin/activate
```

### 2. 安装依赖

```bash
# 确保已激活虚拟环境
pip install -r requirements.txt
```

### 3. 配置 Tushare Token

确保环境变量或配置文件中有有效的 Tushare Token：

```bash
export TUSHARE_TOKEN="你的token"
```

如需使用本地配置文件，可先复制示例文件：
```bash
cp config.json.example config.json
```

## 验收测试用例

### 测试1: 模块独立性验证

**目标**: 确认模块不依赖 Delta_Module，可独立运行

**方法**:

1. 确保 Delta_Module 目录不存在于 Python 路径中
2. 尝试导入本模块

```bash
cd A-stock-HUIJIN-monitor-skill

# 激活虚拟环境（Windows）
venv\Scripts\activate

# 或 Linux/Mac:
# source venv/bin/activate

python -c "from src import config, fetcher, analyzer, reporter, cli, gui; print('All modules imported successfully')"
```

**期望结果**: 所有模块成功导入，无 ImportError

---

### 测试2: 配置模块验证

**目标**: 验证配置模块正常工作

**方法**:

```bash
# 激活虚拟环境后
python -c "from src.config import ETF_LIST, ANALYSIS_PARAMS; print(f'ETF count: {len(ETF_LIST)}'); print(f'MA days: {ANALYSIS_PARAMS[\"ma_days\"]}')"
```

**期望结果**:

- ETF 数量为 24
- MA 天数为 25
- 阈值倍数为 1.25

---

### 测试3: CLI list 命令验证

**目标**: 验证列出ETF功能

**方法**:

```bash
# 激活虚拟环境后
python run_cli.py list
```

**期望结果**: 输出所有24只ETF的代码、名称、类别、持仓主体

---

### 测试4: CLI fetch 命令验证

**目标**: 验证数据获取功能

**方法**:

```bash
# 激活虚拟环境后
python run_cli.py fetch
```

**期望结果**:

- 成功获取至少20只ETF的数据
- 输出每只ETF的成交量、25日均量、量比、是否异动

---

### 测试5: CLI report 命令验证

**目标**: 验证报告生成功能

**方法**:

```bash
# 激活虚拟环境后
python run_cli.py report
```

**期望结果**:

- 输出 Markdown 格式报告
- 包含日期、概要、异动标的列表
- 异动标的用粗体标记

---

### 测试6: CLI JSON格式验证

**目标**: 验证JSON输出（AI友好）

**方法**:

```bash
# 激活虚拟环境后
python run_cli.py report --format json
```

**期望结果**:

- 输出有效的JSON格式
- 包含 summary、results、anomalies 字段

---

### 测试7: CLI summary格式验证

**目标**: 验证简洁摘要输出

**方法**:

```bash
# 激活虚拟环境后
python run_cli.py report --format summary
```

**期望结果**:

- 输出简洁的文本摘要
- 包含日期、异动数量、异动列表

---

### 测试8: 指定ETF验证

**目标**: 验证指定ETF分析

**方法**:

```bash
# 激活虚拟环境后
python run_cli.py report --codes 510300.SH 510050.SH
```

**期望结果**: 只分析指定的2只ETF

---

### 测试9: 自定义参数验证

**目标**: 验证自定义MA天数和阈值

**方法**:

```bash
# 激活虚拟环境后
python run_cli.py report --ma-days 10 --threshold 2.0
```

**期望结果**: 使用自定义参数进行分析

---

### 测试10: Streamlit GUI 验证

**目标**: 验证图形界面可启动

**方法**:

```bash
# 激活虚拟环境后
python run_gui.py
```

**期望结果**:

- Streamlit 服务启动成功
- 浏览器可访问 http://localhost:8501
- 页面显示ETF监控面板

---

### 测试11: 异动判定逻辑验证

**目标**: 验证异动判定正确性

**方法**: 检查代码逻辑或手动验证

**期望结果**:

- 当 成交量 > MA成交量 × 阈值 时，is_anomaly = True
- 否则 is_anomaly = False

---

### 测试12: 错误处理验证

**目标**: 验证错误处理

**方法**:

1. 使用无效的 Tushare Token 运行
2. 请求不存在的ETF代码

**期望结果**:

- 给出清晰的错误提示
- 程序不崩溃

---

## 验收检查清单

| 序号 | 测试项        | 状态 | 备注 |
| ---- | ------------- | ---- | ---- |
| 1    | 模块独立性    | [ ]  |      |
| 2    | 配置模块      | [ ]  |      |
| 3    | CLI list      | [ ]  |      |
| 4    | CLI fetch     | [ ]  |      |
| 5    | CLI report    | [ ]  |      |
| 6    | JSON格式      | [ ]  |      |
| 7    | summary格式   | [ ]  |      |
| 8    | 指定ETF       | [ ]  |      |
| 9    | 自定义参数    | [ ]  |      |
| 10   | Streamlit GUI | [ ]  |      |
| 11   | 异动判定      | [ ]  |      |
| 12   | 错误处理      | [ ]  |      |

## 快速验收脚本

运行自动验收脚本（推荐在虚拟环境下执行）：

```bash
cd A-stock-HUIJIN-monitor-skill

# 激活虚拟环境（Windows）
venv\Scripts\activate

# 或 Linux/Mac:
# source venv/bin/activate

# 运行验收脚本
python run_acceptance.py
```

> 注意：如果在 Windows 终端遇到 Unicode 编码错误（如无法显示 ✓/✗ 符号），可先设置编码后再运行：
>
> ```bash
> set PYTHONIOENCODING=utf-8
> python run_acceptance.py
> ```

脚本会自动执行所有验收测试并生成报告（保存在 `acceptance_report.txt`）。

## 常见问题

### Q1: 导入模块失败

**解决方案**:

1. 确保在项目根目录运行
2. 建议使用虚拟环境：

```bash
# 创建并激活虚拟环境
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# 安装依赖
pip install -r requirements.txt

# 再次尝试导入
python -c "from src import config, fetcher, analyzer, reporter, cli, gui"
```

### Q2: Tushare API 错误

**解决方案**:

1. 确认 Token 正确
2. 检查网络连接
3. 确认 Tushare 账号有效

### Q3: Streamlit 无法启动

**解决方案**:

1. 检查端口 8501 是否被占用
2. 尝试 `streamlit run src/gui.py`
3. 确认已在虚拟环境中安装 streamlit：`pip install streamlit`

### Q4: Windows 终端 Unicode 编码错误

**问题**: 运行验收脚本时出现 `UnicodeEncodeError: 'gbk' codec can't encode character`

**解决方案**:

```bash
# 方法1: 设置环境变量（仅当前会话）
set PYTHONIOENCODING=utf-8
python run_acceptance.py

# 方法2: 使用 UTF-8 编码的终端（如 Windows Terminal、VSCode 终端）
```

## 验收通过标准

所有12项测试全部通过，标记为 [完成]，即表示验收通过。
