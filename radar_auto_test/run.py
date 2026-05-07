import sys
import os
import time
import datetime
import argparse

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)
sys.path.insert(0, os.path.join(BASE_DIR, "..", "sdk", "api", "python"))
sys.path.insert(0, os.path.join(BASE_DIR, "..", "examples", "Python", "USB2LIN"))

from core.logger import log_manager
from core.test_runner import TestRunner
from core.test_case import Priority, TestResult
from core.result_collector import ResultCollector
from utils.lin_device import lin_device
from config.settings import LOG_DIR

TIMESTAMP = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
HTML_REPORT = os.path.join(os.path.dirname(os.path.abspath(__file__)), f"test_report_{TIMESTAMP}.html")

PRIORITY_MAP = {
    "p0": [Priority.P0],
    "p1": [Priority.P1],
    "p2": [Priority.P2],
    "p0p1": [Priority.P0, Priority.P1],
    "all": [Priority.P0, Priority.P1, Priority.P2],
}


def main():
    parser = argparse.ArgumentParser(description="毫米波雷达自动化测试框架")
    parser.add_argument(
        "-p", "--priority",
        choices=["p0", "p1", "p2", "p0p1", "all"],
        default="all",
        help="测试优先级筛选 (默认: all)"
    )
    parser.add_argument(
        "-o", "--output",
        default=HTML_REPORT,
        help=f"HTML报告输出路径 (默认: {HTML_REPORT})"
    )
    args = parser.parse_args()

    priorities = PRIORITY_MAP[args.priority]

    print("=" * 60)
    print("  毫米波雷达自动化测试框架")
    print(f"  优先级筛选: {[p.name for p in priorities]}")
    print(f"  日志目录: {LOG_DIR}")
    print(f"  报告路径: {args.output}")
    print("=" * 60)

    log_manager.init(LOG_DIR, TIMESTAMP)
    log_manager.info("=" * 60)
    log_manager.info("  雷达自动化测试框架启动")
    log_manager.info(f"  优先级: {[p.name for p in priorities]}")
    log_manager.info("=" * 60)

    runner = TestRunner(priorities=priorities)
    try:
        runner.run()
    except Exception as e:
        log_manager.critical(f"测试运行异常: {type(e).__name__}: {str(e)}")
    finally:
        lin_device.release()

    collector = runner.get_collector()
    collector.print_console_summary()
    report_path = collector.generate_html(args.output)
    print(f"\n  HTML测试报告已生成: {report_path}")
    log_manager.info(f"HTML测试报告已生成: {report_path}")


if __name__ == "__main__":
    main()
