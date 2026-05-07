import time
from ctypes import *
from usb2lin_ex import *

from core.test_case import TestCase, Priority
from core.logger import log_manager
from utils.lin_device import lin_device
from utils.uds_client import uds_client
from config.settings import LIN_CHANNEL


class TestReadVoltage(TestCase):
    priority = Priority.P0
    name = "供电电压读取"
    description = "通过UDS 0x22 0xF0 0x04读取供电电压(raw*0.1=V), 校验11V≤V≤12V"

    def run(self):
        log_manager.info("[VOLT] 读取供电电压: 0x22 0xF0 0x04")
        resp = uds_client.request([0x22, 0xF0, 0x04], "供电电压读取")

        if resp is None:
            self.fail("供电电压读取失败: 无UDS响应")
            return

        if len(resp) >= 1 and resp[0] == 0x7F:
            detail = ""
            if len(resp) >= 3:
                detail = f" SID=0x{resp[1]:02X} NRC=0x{resp[2]:02X}"
            self.fail(f"供电电压读取失败 - Negative Response{detail}")
            return

        if len(resp) >= 4 and resp[0] == 0x62:
            raw_value = resp[3]
            voltage = raw_value * 0.1
            log_manager.info(f"[VOLT] 原始值: 0x{raw_value:02X} ({raw_value}), 电压: {voltage:.1f}V")
            if 11.0 <= voltage <= 12.0:
                log_manager.info(f"[VOLT] 供电电压校验通过 (11V ≤ {voltage:.1f}V ≤ 12V)")
            else:
                self.fail(f"供电电压校验失败: {voltage:.1f}V 不在 11V~12V 范围内")
        else:
            self.fail(f"供电电压响应格式异常: {' '.join(f'{b:02X}' for b in resp)}")


class TestReadFault(TestCase):
    priority = Priority.P0
    name = "故障信号读取"
    description = "以10ms间隔读取100次PID=0x14从机帧, 检测bit0(硬件)/bit1(射频)/bit4(LIN)故障"

    STEPS = [
        (0, "雷达硬件检测"),
        (1, "天线射频检测"),
        (4, "LIN通信状态检测"),
    ]

    def run(self):
        dev_handle = lin_device.get_dev_handle()
        log_manager.info("[FAULT] 以10ms间隔读取PID=0x14, 100次")

        LINOutMsg = (LIN_EX_MSG * 256)()
        LINMsg = LIN_EX_MSG()
        LINMsg.MsgType = LIN_EX_MSG_TYPE_MR
        LINMsg.PID = 0x14
        LINMsg.CheckType = LIN_EX_CHECK_STD

        fault_flags = 0
        read_count = 0

        for i in range(100):
            ret = LIN_EX_MasterSync(dev_handle, LIN_CHANNEL, byref(LINMsg), byref(LINOutMsg), 1)
            if ret == 1 and LINOutMsg[0].DataLen > 0:
                read_count += 1
                first_byte = LINOutMsg[0].Data[0]
                if first_byte != 0:
                    fault_flags |= first_byte
            time.sleep(0.01)

        log_manager.info(f"[FAULT] 成功读取: {read_count}/100, 故障字节: 0x{fault_flags:02X}")
        if fault_flags > 0:
            details = []
            for bit, desc in self.STEPS:
                if fault_flags & (1 << bit):
                    details.append(f"bit{bit}({desc})")
            self.fail(f"检测到故障: {', '.join(details)}")
        else:
            log_manager.info("[FAULT] 无故障信号")
