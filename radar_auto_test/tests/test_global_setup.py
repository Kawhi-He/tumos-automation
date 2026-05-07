from core.test_case import TestCase, Priority
from core.logger import log_manager
from utils.lin_device import lin_device
from utils.uds_client import uds_client


class GlobalSetup(TestCase):
    priority = Priority.P0
    name = "[全局初始化] LIN设备+UDS连接"
    description = "扫描并打开USB2XXX设备, 解析LDF文件, 初始化UDS地址结构"

    def run(self):
        ok = lin_device.init()
        if not ok:
            self.fail("LIN设备初始化失败")
            return
        uds_client.init()
        log_manager.info("[SETUP] 全局初始化完成")
