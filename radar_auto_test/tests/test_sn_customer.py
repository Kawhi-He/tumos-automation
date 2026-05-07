import time
from ctypes import *
from lin_uds import *
from usb2lin_ex import *

from core.test_case import TestCase, Priority
from core.logger import log_manager
from utils.lin_device import lin_device
from utils.uds_client import uds_client
from config.settings import LIN_CHANNEL, NEW_SN_1, NEW_SN_2


class TestWriteSN1(TestCase):
    priority = Priority.P1
    name = "写入SN号(第一个)"
    description = f"通过UDS 0x2E写入SN到F100地址: {NEW_SN_1}"

    def run(self):
        sn = NEW_SN_1
        log_manager.info(f"[SN_W] 写入SN(第一个): {sn}")
        sn_bytes = sn.encode('ascii')
        req = [0x2E, 0xF1, 0x00] + list(sn_bytes)
        resp = uds_client.request(req, "SN写入(第一个)")

        if resp is None:
            self.fail("SN写入失败: 无UDS响应")
            return
        if len(resp) >= 1 and resp[0] == 0x6E:
            log_manager.info(f"[SN_W] SN写入成功 - Positive Response (0x6E)")
        elif len(resp) >= 1 and resp[0] == 0x7F:
            detail = ""
            if len(resp) >= 3:
                detail = f" SID=0x{resp[1]:02X} NRC=0x{resp[2]:02X}"
            self.fail(f"SN写入失败 - Negative Response{detail}")
        else:
            self.fail(f"SN写入响应异常: {' '.join(f'{b:02X}' for b in resp)}")


class TestWriteSN2(TestCase):
    priority = Priority.P1
    name = "写入SN号(第二个)"
    description = f"通过UDS 0x2E写入SN到F100地址: {NEW_SN_2}"

    def run(self):
        sn = NEW_SN_2
        log_manager.info(f"[SN_W] 写入SN(第二个): {sn}")
        sn_bytes = sn.encode('ascii')
        req = [0x2E, 0xF1, 0x00] + list(sn_bytes)
        resp = uds_client.request(req, "SN写入(第二个)")

        if resp is None:
            self.fail("SN写入失败: 无UDS响应")
            return
        if len(resp) >= 1 and resp[0] == 0x6E:
            log_manager.info(f"[SN_W] SN写入成功 - Positive Response (0x6E)")
        elif len(resp) >= 1 and resp[0] == 0x7F:
            detail = ""
            if len(resp) >= 3:
                detail = f" SID=0x{resp[1]:02X} NRC=0x{resp[2]:02X}"
            self.fail(f"SN写入失败 - Negative Response{detail}")
        else:
            self.fail(f"SN写入响应异常: {' '.join(f'{b:02X}' for b in resp)}")


class TestReadSN(TestCase):
    priority = Priority.P1
    name = "读取雷达SN号"
    description = "通过UDS 0x22 0xF1 0x00读取23字节ASCII SN号, 校验Positive Response(0x62)"

    def run(self):
        log_manager.info("[SN_R] 读取雷达SN号: 0x22 0xF1 0x00")
        resp = uds_client.request([0x22, 0xF1, 0x00], "SN号读取")

        if resp is None:
            self.fail("SN号读取失败: 无UDS响应")
            return

        if len(resp) >= 1 and resp[0] == 0x7F:
            detail = ""
            if len(resp) >= 3:
                detail = f" SID=0x{resp[1]:02X} NRC=0x{resp[2]:02X}"
            self.fail(f"SN号读取失败 - Negative Response{detail}")
            return

        if len(resp) >= 4 and resp[0] == 0x62:
            sn_bytes = []
            for i in range(3, min(3 + 23, len(resp))):
                if resp[i] != 0xFF:
                    sn_bytes.append(resp[i])
            if sn_bytes:
                sn_ascii = ''.join([chr(b) if 32 <= b < 127 else '.' for b in sn_bytes])
                log_manager.info(f"[SN_R] SN号(ASCII): {sn_ascii} (长度: {len(sn_bytes)}字节)")
            else:
                self.fail("SN号解析失败: 有效字节数为0")
        else:
            self.fail(f"SN号响应格式异常: 首字节=0x{resp[0]:02X}")


class TestCustomerMode(TestCase):
    priority = Priority.P1
    name = "客户模式配置"
    description = "发送10帧唤醒报文(10ms间隔)后, 2秒内通过UDS 0x10 0x01进入客户模式, 校验Positive Response(0x50)"

    def run(self):
        dev_handle = lin_device.get_dev_handle()

        log_manager.info("[CUST] 发送唤醒报文: PID=0x14, 10帧, 间隔10ms")
        success_count = 0
        LINOutMsg = (LIN_EX_MSG * 256)()
        LINMsg = LIN_EX_MSG()
        LINMsg.MsgType = LIN_EX_MSG_TYPE_MR
        LINMsg.PID = 0x14
        LINMsg.CheckType = LIN_EX_CHECK_STD

        for i in range(10):
            ret = LIN_EX_MasterSync(dev_handle, LIN_CHANNEL, byref(LINMsg), byref(LINOutMsg), 1)
            if ret == 1:
                success_count += 1
            time.sleep(0.01)
        log_manager.info(f"[CUST] 唤醒报文发送完成: {success_count}/10")

        log_manager.info("[CUST] 发送客户模式配置请求: 0x10 0x01")
        resp = uds_client.request([0x10, 0x01], "客户模式配置")

        if resp is None:
            self.fail("客户模式配置失败: 无UDS响应")
            return

        if len(resp) >= 1 and resp[0] == 0x50:
            log_manager.info("[CUST] 客户模式配置成功 - Positive Response (0x50)")
        elif len(resp) >= 1 and resp[0] == 0x7F:
            detail = ""
            if len(resp) >= 3:
                detail = f" SID=0x{resp[1]:02X} NRC=0x{resp[2]:02X}"
            self.fail(f"客户模式配置失败 - Negative Response{detail}")
        else:
            self.fail(f"客户模式配置响应异常: {' '.join(f'{b:02X}' for b in resp)}")
