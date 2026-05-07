import time
from ctypes import *
from lin_uds import *
from usb2lin_ex import *

from core.test_case import TestCase, Priority
from core.logger import log_manager
from utils.lin_device import lin_device
from utils.uds_client import uds_client
from config.settings import LIN_CHANNEL


class TestFctModeEntry(TestCase):
    priority = Priority.P0
    name = "FCT模式进入测试"
    description = "发送400帧唤醒报文(10ms间隔)后等待4秒, 2秒内通过UDS 0x10 0x62进入FCT模式, 校验Positive Response(0x50)"

    def run(self):
        dev_handle = lin_device.get_dev_handle()

        log_manager.info("[FCT] 发送唤醒报文: PID=0x14, 400帧, 间隔10ms")
        success_count = 0
        LINOutMsg = (LIN_EX_MSG * 256)()
        LINMsg = LIN_EX_MSG()
        LINMsg.MsgType = LIN_EX_MSG_TYPE_MR
        LINMsg.PID = 0x14
        LINMsg.CheckType = LIN_EX_CHECK_STD

        for i in range(400):
            ret = LIN_EX_MasterSync(dev_handle, LIN_CHANNEL, byref(LINMsg), byref(LINOutMsg), 1)
            if ret == 1:
                success_count += 1
            time.sleep(0.01)
        log_manager.info(f"[FCT] 唤醒报文发送完成: {success_count}/400")
        log_manager.info("[FCT] 等待4秒确保雷达射频启动...")
        time.sleep(4)

        log_manager.info("[FCT] 发送FCT模式进入请求: 0x10 0x62 0x52 0x24 0x64 0x59")
        fct_start = time.time()
        resp = uds_client.request([0x10, 0x62, 0x52, 0x24, 0x64, 0x59], "FCT模式进入")
        fct_elapsed = time.time() - fct_start

        if fct_elapsed > 2.0:
            log_manager.warning(f"[FCT] FCT配置耗时 {fct_elapsed:.3f}s > 2s")

        if resp is None:
            self.fail("FCT模式进入失败: 无UDS响应")
            return

        if len(resp) >= 1 and resp[0] == 0x50:
            log_manager.info("[FCT] FCT模式进入成功 - Positive Response (0x50)")
        elif len(resp) >= 1 and resp[0] == 0x7F:
            detail = ""
            if len(resp) >= 3:
                detail = f" SID=0x{resp[1]:02X} NRC=0x{resp[2]:02X}"
            self.fail(f"FCT模式进入失败 - Negative Response{detail}")
        else:
            self.fail(f"FCT模式响应格式异常: {' '.join(f'{b:02X}' for b in resp)}")


class TestReadSoftwareVersion(TestCase):
    priority = Priority.P0
    name = "软件版本号读取"
    description = "通过UDS 0x22 0xF1 0x95读取64字节ASCII软件版本号, 校验Positive Response(0x62)"

    def run(self):
        log_manager.info("[VER] 读取软件版本号: 0x22 0xF1 0x95")
        resp = uds_client.request([0x22, 0xF1, 0x95], "软件版本号读取")

        if resp is None:
            self.fail("软件版本号读取失败: 无UDS响应")
            return

        if len(resp) >= 1 and resp[0] == 0x7F:
            detail = ""
            if len(resp) >= 3:
                detail = f" SID=0x{resp[1]:02X} NRC=0x{resp[2]:02X}"
            self.fail(f"软件版本号读取失败 - Negative Response{detail}")
            return

        if len(resp) >= 1 and resp[0] == 0x62:
            ver_bytes = []
            for i in range(3, min(len(resp), 67)):
                if resp[i] == 0x00:
                    break
                if resp[i] != 0xFF:
                    ver_bytes.append(resp[i])
            if ver_bytes:
                ver_ascii = ''.join([chr(b) if 32 <= b < 127 else '.' for b in ver_bytes])
                log_manager.info(f"[VER] 软件版本号(ASCII): {ver_ascii} (长度: {len(ver_bytes)}字节)")
            else:
                self.fail("软件版本号解析失败: 有效字节数为0")
        else:
            self.fail(f"软件版本号响应格式异常: 首字节=0x{resp[0]:02X}")
