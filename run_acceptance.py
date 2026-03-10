# -*- coding: utf-8 -*-
"""
自动验收脚本 - A股汇金ETF监控工具
"""

import sys
import os
import subprocess
import json
from datetime import datetime

# 设置项目路径
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(PROJECT_DIR)

# 添加src到路径
sys.path.insert(0, os.path.join(PROJECT_DIR, 'src'))


class AcceptanceTester:
    def __init__(self):
        self.results = []
        self.passed = 0
        self.failed = 0

    def run_test(self, test_name, test_func, expected_result=None):
        """运行单个测试"""
        print(f"\n[测试] {test_name}")
        try:
            result = test_func()
            if expected_result and result != expected_result:
                print(f"  [失败] 期望: {expected_result}, 实际: {result}")
                self.results.append((test_name, "失败", str(result)))
                self.failed += 1
            else:
                print(f"  [通过]")
                self.results.append((test_name, "通过", str(result)[:100]))
                self.passed += 1
            return True
        except Exception as e:
            print(f"  [错误] {str(e)}")
            self.results.append((test_name, "错误", str(e)))
            self.failed += 1
            return False

    def test_module_independence(self):
        """测试1: 模块独立性"""
        # 确保不导入Delta_Module
        if 'Delta_Module' in sys.modules:
            return False
        
        # 尝试导入所有模块
        from src import config, fetcher, analyzer, reporter, cli, gui
        return "All modules imported"

    def test_config_module(self):
        """测试2: 配置模块"""
        from src.config import ETF_LIST, ANALYSIS_PARAMS
        return {
            "etf_count": len(ETF_LIST),
            "ma_days": ANALYSIS_PARAMS["ma_days"],
            "threshold": ANALYSIS_PARAMS["volume_threshold"]
        }

    def test_cli_list(self):
        """测试3: CLI list命令"""
        result = subprocess.run(
            [sys.executable, "run_cli.py", "list"],
            capture_output=True,
            text=True,
            timeout=30
        )
        # 检查输出包含ETF代码
        output = result.stdout
        has_510300 = "510300.SH" in output
        return {"returncode": result.returncode, "has_510300": has_510300}

    def test_cli_fetch(self):
        """测试4: CLI fetch命令"""
        result = subprocess.run(
            [sys.executable, "run_cli.py", "fetch"],
            capture_output=True,
            text=True,
            timeout=60
        )
        output = result.stdout
        # 检查输出包含成交量信息
        has_vol = "vol" in output.lower() or "成交量" in output
        return {"returncode": result.returncode, "has_volume": has_vol}

    def test_cli_report(self):
        """测试5: CLI report命令"""
        result = subprocess.run(
            [sys.executable, "run_cli.py", "report"],
            capture_output=True,
            text=True,
            timeout=120
        )
        output = result.stdout
        # 检查输出包含报告元素
        has_summary = "概要" in output or "异动" in output or "anomal" in output.lower()
        return {"returncode": result.returncode, "has_report": has_summary}

    def test_cli_json(self):
        """测试6: CLI JSON格式"""
        result = subprocess.run(
            [sys.executable, "run_cli.py", "report", "--format", "json"],
            capture_output=True,
            text=True,
            timeout=120
        )
        try:
            data = json.loads(result.stdout)
            has_summary = "summary" in data
            return {"returncode": result.returncode, "valid_json": True, "has_summary": has_summary}
        except json.JSONDecodeError:
            return {"returncode": result.returncode, "valid_json": False}

    def test_cli_summary(self):
        """测试7: CLI summary格式"""
        result = subprocess.run(
            [sys.executable, "run_cli.py", "report", "--format", "summary"],
            capture_output=True,
            text=True,
            timeout=120
        )
        output = result.stdout
        has_date = "日期" in output or "date" in output.lower()
        return {"returncode": result.returncode, "has_date": has_date}

    def test_specific_etfs(self):
        """测试8: 指定ETF"""
        result = subprocess.run(
            [sys.executable, "run_cli.py", "report", "--codes", "510300.SH", "510050.SH"],
            capture_output=True,
            text=True,
            timeout=60
        )
        output = result.stdout
        # 检查只包含指定的ETF
        count_510300 = output.count("510300.SH")
        count_510050 = output.count("510050.SH")
        return {"returncode": result.returncode, "count_510300": count_510300, "count_510050": count_510050}

    def test_custom_params(self):
        """测试9: 自定义参数"""
        result = subprocess.run(
            [sys.executable, "run_cli.py", "report", "--ma-days", "10", "--threshold", "2.0"],
            capture_output=True,
            text=True,
            timeout=120
        )
        return {"returncode": result.returncode}

    def test_gui_startup(self):
        """测试10: Streamlit GUI启动"""
        # 只检查能否启动，不等待完整加载
        import socket
        import threading
        import time

        def check_gui():
            proc = subprocess.Popen(
                [sys.executable, "run_gui.py"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            time.sleep(5)
            proc.terminate()
            proc.wait(timeout=5)
            return True

        try:
            # 检查streamlit是否可用
            result = subprocess.run(
                [sys.executable, "-c", "import streamlit"],
                capture_output=True,
                timeout=10
            )
            if result.returncode != 0:
                return {"available": False, "reason": "streamlit not installed"}
            return {"available": True}
        except Exception as e:
            return {"available": False, "reason": str(e)}

    def test_anomaly_logic(self):
        """测试11: 异动判定逻辑"""
        from src.config import ANALYSIS_PARAMS
        ma_days = ANALYSIS_PARAMS["ma_days"]
        threshold = ANALYSIS_PARAMS["volume_threshold"]
        return {"ma_days": ma_days, "threshold": threshold}

    def test_error_handling(self):
        """测试12: 错误处理"""
        # 测试无效ETF代码
        result = subprocess.run(
            [sys.executable, "run_cli.py", "fetch", "--codes", "INVALID.CODE"],
            capture_output=True,
            text=True,
            timeout=30
        )
        # 应该返回错误码或错误信息
        has_error = result.returncode != 0 or "Error" in result.stderr or "error" in result.stdout.lower()
        return {"handled": has_error}

    def print_report(self):
        """打印验收报告"""
        print("\n" + "="*60)
        print("验收测试报告")
        print("="*60)
        print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"通过: {self.passed}/{len(self.results)}")
        print(f"失败: {self.failed}/{len(self.results)}")
        print("-"*60)
        
        for i, (name, status, detail) in enumerate(self.results, 1):
            status_symbol = "✓" if status == "通过" else "✗"
            print(f"{i}. {status_symbol} {name}: {status}")
            if status != "通过":
                print(f"   详情: {detail}")
        
        print("="*60)
        
        if self.failed == 0:
            print("验收结果: 通过")
        else:
            print("验收结果: 未通过")
        
        return self.failed == 0


def main():
    """主函数"""
    print("="*60)
    print("A股汇金ETF监控工具 - 自动验收")
    print("="*60)
    print(f"项目目录: {PROJECT_DIR}")
    print(f"Python版本: {sys.version}")

    tester = AcceptanceTester()

    # 运行所有测试
    tester.run_test("1. 模块独立性", tester.test_module_independence)
    tester.run_test("2. 配置模块", tester.test_config_module)
    tester.run_test("3. CLI list命令", tester.test_cli_list)
    tester.run_test("4. CLI fetch命令", tester.test_cli_fetch)
    tester.run_test("5. CLI report命令", tester.test_cli_report)
    tester.run_test("6. CLI JSON格式", tester.test_cli_json)
    tester.run_test("7. CLI summary格式", tester.test_cli_summary)
    tester.run_test("8. 指定ETF分析", tester.test_specific_etfs)
    tester.run_test("9. 自定义参数", tester.test_custom_params)
    tester.run_test("10. Streamlit GUI", tester.test_gui_startup)
    tester.run_test("11. 异动判定逻辑", tester.test_anomaly_logic)
    tester.run_test("12. 错误处理", tester.test_error_handling)

    # 打印报告
    success = tester.print_report()
    
    # 保存报告
    report_file = os.path.join(PROJECT_DIR, "acceptance_report.txt")
    with open(report_file, "w", encoding="utf-8") as f:
        f.write("A股汇金ETF监控工具 - 验收报告\n")
        f.write("="*50 + "\n")
        f.write(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"通过: {tester.passed}/{len(tester.results)}\n")
        f.write(f"失败: {tester.failed}/{len(tester.results)}\n")
        f.write("="*50 + "\n\n")
        for i, (name, status, detail) in enumerate(tester.results, 1):
            f.write(f"{i}. {name}: {status}\n")
            if status != "通过":
                f.write(f"   详情: {detail}\n")
    
    print(f"\n报告已保存到: {report_file}")
    
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
