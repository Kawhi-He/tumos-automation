import sys
import time
import traceback
from enum import Enum


class Priority(Enum):
    P0 = 0
    P1 = 1
    P2 = 2


class TestResult(Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    ERROR = "ERROR"
    SKIP = "SKIP"


class TestCase:
    priority = Priority.P2
    name = ""
    description = ""

    def __init__(self):
        self.result = TestResult.SKIP
        self.error_msg = ""
        self.start_time = None
        self.end_time = None
        self.duration_ms = 0

    def setup(self):
        return True

    def run(self):
        raise NotImplementedError

    def teardown(self):
        pass

    def execute(self):
        self.start_time = time.time()

        try:
            setup_ok = self.setup()
            if not setup_ok:
                self.result = TestResult.FAIL
                self.error_msg = "SETUP失败"
                self.end_time = time.time()
                self.duration_ms = (self.end_time - self.start_time) * 1000
                return self.result

            self.run()
            if self.result not in (TestResult.FAIL, TestResult.ERROR):
                self.result = TestResult.PASS

        except Exception as e:
            self.result = TestResult.ERROR
            self.error_msg = f"{type(e).__name__}: {str(e)}\n{traceback.format_exc()}"
        finally:
            try:
                self.teardown()
            except Exception as e:
                if self.result == TestResult.PASS:
                    self.result = TestResult.ERROR
                    self.error_msg = f"TEARDOWN异常: {type(e).__name__}: {str(e)}"

            self.end_time = time.time()
            self.duration_ms = (self.end_time - self.start_time) * 1000

        return self.result

    def fail(self, msg):
        self.result = TestResult.FAIL
        self.error_msg = msg

    def error(self, msg):
        self.result = TestResult.ERROR
        self.error_msg = msg

    def skip(self, msg):
        self.result = TestResult.SKIP
        self.error_msg = msg

    @classmethod
    def get_priority(cls):
        return cls.priority

    @classmethod
    def get_name(cls):
        return cls.name or cls.__name__

    @classmethod
    def get_description(cls):
        return cls.description or cls.__doc__ or ""
