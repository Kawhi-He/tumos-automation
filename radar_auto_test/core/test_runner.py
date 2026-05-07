import sys
import os
import time
import importlib
import pkgutil

from core.logger import log_manager
from core.test_case import Priority, TestResult
from core.result_collector import ResultCollector


class TestRunner:
    def __init__(self, priorities=None):
        self.priorities = priorities or [Priority.P0]
        self.collector = ResultCollector()
        self.test_cases = []

    def discover(self, tests_package="tests"):
        package = importlib.import_module(tests_package)
        package_path = os.path.dirname(package.__file__)

        for _, module_name, is_pkg in pkgutil.iter_modules([package_path]):
            if is_pkg or module_name.startswith("_"):
                continue
            full_name = f"{tests_package}.{module_name}"
            mod = importlib.import_module(full_name)
            for attr_name in dir(mod):
                attr = getattr(mod, attr_name)
                if not isinstance(attr, type):
                    continue
                if attr.__name__ == "TestCase":
                    continue
                try:
                    if issubclass(attr, __import__('core.test_case', fromlist=['TestCase']).TestCase):
                        pass
                except Exception:
                    continue

                if getattr(attr, "priority", None) is None:
                    continue
                yield attr

    def run(self):
        log_manager.info("=" * 60)
        log_manager.info("  雷达自动化测试框架启动")
        log_manager.info("=" * 60)
        log_manager.info(f"  筛选优先级: {[p.name for p in self.priorities]}")

        self.collector.start()

        from core.test_case import TestCase
        all_classes = list(self.discover())
        all_classes.sort(key=lambda cls: (cls.priority.value, cls.__name__))

        for cls in all_classes:
            if cls.priority not in self.priorities:
                log_manager.info(f"[SKIP] {cls.get_name()} - 优先级 {cls.priority.name} 不在筛选范围内")
                continue

            log_manager.info(f"[RUN ] [{cls.priority.name}] {cls.get_name()}")
            print(f"\n{'─'*60}")
            print(f"  [{cls.priority.name}] {cls.get_name()}: {cls.get_description()[:80]}")
            print(f"{'─'*60}")

            instance = cls()
            result = instance.execute()
            self.collector.add(instance)

            status_icon = "PASS" if result == TestResult.PASS else ("FAIL" if result == TestResult.FAIL else "ERROR")
            log_manager.info(f"[{'OK' if result == TestResult.PASS else 'FAIL'}] {cls.get_name()} => {result.value}")
            if instance.error_msg:
                log_manager.err(f"[DETAIL] {cls.get_name()}: {instance.error_msg[:200]}")

        self.collector.end()
        self._print_paths()

    def _print_paths(self):
        paths = log_manager.get_paths()
        log_manager.info("=" * 60)
        log_manager.info("  日志文件:")
        log_manager.info(f"    ALL  日志: {paths['all']}")
        log_manager.info(f"    PORT 日志: {paths['port']}")
        log_manager.info(f"    ERROR日志: {paths['error']}")
        log_manager.info("=" * 60)

    def get_collector(self):
        return self.collector
