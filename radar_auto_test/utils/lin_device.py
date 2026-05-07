import sys
import os

_current_dir = os.path.dirname(os.path.abspath(__file__))
_project_dir = os.path.dirname(_current_dir)
_root_dir = os.path.dirname(_project_dir)

_sdk_path = os.path.join(_root_dir, "sdk", "api", "python")
_usb2lin_path = os.path.join(_root_dir, "examples", "Python", "USB2LIN")

sys.path.insert(0, _sdk_path)
sys.path.insert(0, _usb2lin_path)

from ctypes import *
from usb_device import *
from ldf_parser import *
from usb2lin_ex import *

from config.settings import LDF_FILE_PATH, LIN_CHANNEL
from core.logger import log_manager


class LinDevice:
    def __init__(self):
        self.dev_handles = None
        self.ldf_handle = None
        self._master_handle = None

    def init(self):
        log_manager.info("[LIN_DEV] 开始扫描USB2XXX设备...")
        handles = (c_uint * 20)()
        ret = USB_ScanDevice(byref(handles))
        if ret == 0:
            log_manager.err("[LIN_DEV] 未检测到USB2XXX设备")
            return False
        log_manager.info(f"[LIN_DEV] 检测到 {ret} 个USB2XXX设备")

        ret = USB_OpenDevice(handles[0])
        if not bool(ret):
            log_manager.err("[LIN_DEV] 打开设备失败")
            return False
        log_manager.info("[LIN_DEV] 设备打开成功")

        ldf_handle = LDF_ParserFile(handles[0], LIN_CHANNEL, LIN_EX_MASTER, LDF_FILE_PATH)
        if ldf_handle == 0:
            log_manager.err("[LIN_DEV] 解析LDF文件失败")
            USB_CloseDevice(handles[0])
            return False
        log_manager.info("[LIN_DEV] LDF文件解析成功")

        self.dev_handles = handles
        self.ldf_handle = c_uint64(ldf_handle)
        log_manager.info("[LIN_DEV] LIN设备初始化完成")
        return True

    def get_dev_handle(self):
        if self.dev_handles is None:
            return None
        return self.dev_handles[0]

    def release(self):
        if self.ldf_handle is not None:
            LDF_Release(self.ldf_handle)
            self.ldf_handle = None
            log_manager.info("[LIN_DEV] LDF资源已释放")
        if self.dev_handles is not None:
            USB_CloseDevice(self.dev_handles[0])
            self.dev_handles = None
            log_manager.info("[LIN_DEV] 设备已关闭")

    def run_schedule(self, schedule_name, count=1):
        if self.ldf_handle is None:
            return False
        ret = LDF_ExeSchToBus(self.ldf_handle, schedule_name.encode('ascii'), count)
        return ret == LDF_PARSER_OK

    def run_frame(self, frame_name, count=1):
        if self.ldf_handle is None:
            return False
        ret = LDF_ExeFrameToBus(self.ldf_handle, frame_name.encode('ascii'), count)
        return ret == LDF_PARSER_OK

    def set_signal(self, frame_name, signal_name, value):
        if self.ldf_handle is None:
            return False
        ret = LDF_SetSignalValue(
            self.ldf_handle,
            frame_name.encode('ascii'),
            signal_name.encode('ascii'),
            c_double(value)
        )
        return ret == LDF_PARSER_OK

    def get_signal_str(self, frame_name, signal_name):
        if self.ldf_handle is None:
            return None
        buf = (c_char * 64)()
        ret = LDF_GetSignalValueStr(
            self.ldf_handle,
            frame_name.encode('ascii'),
            signal_name.encode('ascii'),
            buf
        )
        if ret != LDF_PARSER_OK:
            return None
        return bytes(buf.value).decode('ascii')


lin_device = LinDevice()
