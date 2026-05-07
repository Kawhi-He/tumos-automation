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
from lin_uds import *

from config.settings import LIN_CHANNEL, UDS_REQ_ID, UDS_RES_ID, UDS_NAD, UDS_TIMEOUT_MS
from core.logger import log_manager
from utils.lin_device import lin_device


class UdsClient:
    def __init__(self):
        self.uds_addr = None

    def init(self):
        addr = LIN_UDS_ADDR()
        addr.ReqID = UDS_REQ_ID
        addr.ResID = UDS_RES_ID
        addr.NAD = UDS_NAD
        addr.CheckType = 0
        addr.STmin = 0
        self.uds_addr = addr
        log_manager.info("[UDS] UDS地址结构初始化完成")
        return True

    def request(self, req_data, desc=""):
        dev_handle = lin_device.get_dev_handle()
        if dev_handle is None:
            log_manager.err(f"[UDS] 设备句柄无效 ({desc})")
            return None

        if isinstance(req_data, list):
            req_data = bytes(req_data)
        req_len = len(req_data)
        req_array = (c_ubyte * req_len)(*req_data)
        log_manager.port_send(req_data)
        log_manager.info(f"[UDS] 发送请求 ({desc}): {' '.join(f'{b:02X}' for b in req_data)}")

        ret_req = LIN_UDS_Request(dev_handle, LIN_CHANNEL, byref(self.uds_addr), req_array, req_len)
        if ret_req != LIN_UDS_OK:
            log_manager.err(f"[UDS] 请求发送失败 ({desc}): 错误码={ret_req}")
            return None

        res_buf = (c_ubyte * 64)()
        ret_res = LIN_UDS_Response(dev_handle, LIN_CHANNEL, byref(self.uds_addr), res_buf, UDS_TIMEOUT_MS)
        if ret_res < 0:
            log_manager.err(f"[UDS] 响应失败 ({desc}): 错误码={ret_res}")
            return None

        resp_data = bytes(res_buf[:ret_res])
        log_manager.port_recv(resp_data)
        log_manager.info(f"[UDS] 收到响应 ({desc}): {' '.join(f'{b:02X}' for b in resp_data)}")
        return resp_data


uds_client = UdsClient()
