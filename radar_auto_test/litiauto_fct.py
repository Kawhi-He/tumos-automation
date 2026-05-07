"""
文件说明：雷达FCT模式测试程序 - 连接图莫斯设备，进入FCT模式，读取软件版本/供电电压/故障信号/SN号，客户模式配置
更多帮助：www.toomoss.com
"""

from ctypes import *
import platform
import time
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "examples", "Python", "USB2LIN"))

from usb_device import *
from usb2lin_ex import *
from lin_uds import *


LIN_CHANNEL = 0
LIN_BAUDRATE = 19200


class FCT_TEST_RESULT(Structure):
    _fields_ = [
        ("enter_fct_success", c_bool),
        ("sw_version_read", c_bool),
        ("voltage_read", c_bool),
        ("fault_check", c_bool),
        ("sn_read", c_bool),
        ("customer_mode_success", c_bool),
        ("sw_version", c_char * 64),
        ("voltage_value", c_float),
        ("fault_flags", c_ubyte),
        ("sn_value", c_char * 32),
        ("error_message", c_char * 256)
    ]


def init_device():
    DevHandles = (c_uint * 20)()
    ret = USB_ScanDevice(byref(DevHandles))
    if ret == 0:
        print("[ERROR] 未检测到USB2XXX设备")
        return None, None
    print(f"[OK] 检测到 {ret} 个USB2XXX设备")

    ret = USB_OpenDevice(DevHandles[0])
    if not bool(ret):
        print("[ERROR] 打开设备失败")
        return None, None
    print("[OK] 设备打开成功")

    USB2XXXInfo = DEVICE_INFO()
    USB2XXXFunctionString = (c_char * 256)()
    ret = DEV_GetDeviceInfo(DevHandles[0], byref(USB2XXXInfo), byref(USB2XXXFunctionString))
    if bool(ret):
        print("[OK] USB2XXX设备信息:")
        print(f"    --固件名称: %s" % bytes(USB2XXXInfo.FirmwareName).decode('ascii'))
        print(f"    --固件版本: v%d.%d.%d" % (
            (USB2XXXInfo.FirmwareVersion >> 24) & 0xFF,
            (USB2XXXInfo.FirmwareVersion >> 16) & 0xFF,
            USB2XXXInfo.FirmwareVersion & 0xFFFF))
        print(f"    --硬件版本: v%d.%d.%d" % (
            (USB2XXXInfo.HardwareVersion >> 24) & 0xFF,
            (USB2XXXInfo.HardwareVersion >> 16) & 0xFF,
            USB2XXXInfo.HardwareVersion & 0xFFFF))
        print(f"    --序列号: ", end='')
        for i in range(0, len(USB2XXXInfo.SerialNumber)):
            print("%08X" % USB2XXXInfo.SerialNumber[i], end='')
        print("")
    else:
        print("[WARNING] 获取设备信息失败")

    return DevHandles, DevHandles[0]


def init_lin_master(DevHandle, LINIndex, BaudRate):
    ret = LIN_EX_Init(DevHandle, LINIndex, BaudRate, LIN_EX_MASTER)
    if ret != LIN_EX_SUCCESS:
        print(f"[ERROR] 初始化LIN主机失败，错误码: {ret}")
        return False
    print(f"[OK] LIN主机初始化成功，波特率: {BaudRate}")
    return True


def send_wakeup_frames(DevHandle, LINIndex, count=400, interval_ms=10):
    LINOutMsg = (LIN_EX_MSG * 256)()
    LINMsg = LIN_EX_MSG()
    LINMsg.MsgType = LIN_EX_MSG_TYPE_MW
    LINMsg.Timestamp = 0
    LINMsg.PID = 0x14
    LINMsg.CheckType = LIN_EX_CHECK_STD
    LINMsg.DataLen = 8
    for i in range(8):
        LINMsg.Data[i] = 0xFF

    print(f"[INFO] 发送唤醒报文(PID=0x14), 共{count}帧, 间隔{interval_ms}ms...")
    success_count = 0
    for i in range(count):
        ret = LIN_EX_MasterSync(DevHandle, LINIndex, byref(LINMsg), byref(LINOutMsg), 1)
        if ret == 1:
            success_count += 1
        if interval_ms > 0:
            time.sleep(interval_ms / 1000.0)

    print(f"[OK] 唤醒报文发送完成, 成功: {success_count}/{count}")
    return success_count == count


def enter_fct_mode_uds(DevHandle, LINIndex):
    print("\n========== 进入FCT模式 ==========")
    print("[INFO] 必须在唤醒报文结束后2秒内完成FCT模式配置")

    UDSAddr = LIN_UDS_ADDR()
    UDSAddr.ReqID = 0x3C
    UDSAddr.ResID = 0x3D
    UDSAddr.NAD = 0x6F
    UDSAddr.CheckType = 0
    UDSAddr.STmin = 10

    req_data = (c_ubyte * 6)(
        0x10, 0x62, 0x52, 0x24, 0x64, 0x59
    )

    print("[INFO] 发送FCT模式进入请求...")
    print(f"    帧ID=0x3C, NAD=0x6F")
    print(f"    数据: 0x10 0x62 0x52 0x24 0x64 0x59")

    res_data = (c_ubyte * 256)()
    ret = LIN_UDS_Request(DevHandle, LINIndex, byref(UDSAddr), req_data, 6)
    if ret < 0:
        print(f"[ERROR] LIN UDS请求失败，错误码: {ret}")
        return False

    time.sleep(0.1)

    ret = LIN_UDS_Response(DevHandle, LINIndex, byref(UDSAddr), res_data, 2000)
    if ret < 0:
        print(f"[ERROR] LIN UDS响应超时或失败，错误码: {ret}")
        print("[FAIL] FCT模式进入失败 - 无响应")
        return False

    print(f"[INFO] 收到FCT模式响应，长度: {ret}")
    print("    响应数据: ", end='')
    for i in range(min(ret, 8)):
        print(f"0x{res_data[i]:02X} ", end='')
    print("")

    if ret >= 2:
        if res_data[0] == 0x50:
            print("[PASS] FCT模式进入成功 - Positive Response (0x50)")
            return True
        elif res_data[0] == 0x7F:
            print(f"[FAIL] FCT模式进入失败 - Negative Response")
            if ret >= 3:
                print(f"    服务ID: 0x{res_data[1]:02X}, 错误码: 0x{res_data[2]:02X}")
            return False

    print(f"[FAIL] FCT模式响应格式异常")
    return False


def read_software_version(DevHandle, LINIndex):
    print("\n========== 读取内部软件版本号 ==========")

    UDSAddr = LIN_UDS_ADDR()
    UDSAddr.ReqID = 0x3C
    UDSAddr.ResID = 0x3D
    UDSAddr.NAD = 0x6F
    UDSAddr.CheckType = 0
    UDSAddr.STmin = 10

    req_data = (c_ubyte * 3)(
        0x22, 0xF1, 0x95
    )

    print("[INFO] 发送软件版本号读取请求...")
    print(f"    帧ID=0x3C, NAD=0x6F, SID=0x22, DID=0xF195")

    res_data = (c_ubyte * 256)()
    ret = LIN_UDS_Request(DevHandle, LINIndex, byref(UDSAddr), req_data, 3)
    if ret < 0:
        print(f"[ERROR] LIN UDS请求失败，错误码: {ret}")
        return None

    time.sleep(0.1)

    ret = LIN_UDS_Response(DevHandle, LINIndex, byref(UDSAddr), res_data, 5000)
    if ret < 0:
        print(f"[ERROR] LIN UDS响应超时或失败，错误码: {ret}")
        print("[FAIL] 软件版本号读取失败 - 无响应")
        return None

    print(f"[INFO] 收到软件版本号响应，长度: {ret}")
    print("    响应数据: ", end='')
    for i in range(min(ret, 64)):
        print(f"0x{res_data[i]:02X} ", end='')
    print("")

    if ret >= 1:
        if res_data[0] == 0x7F:
            print(f"[FAIL] 软件版本号读取失败 - Negative Response")
            if ret >= 3:
                print(f"    服务ID: 0x{res_data[1]:02X}, 错误码: 0x{res_data[2]:02X}")
            return None
        elif res_data[0] == 0x62:
            ver_bytes = []
            for i in range(3, min(ret, 67)):
                if res_data[i] == 0x00:
                    break
                if res_data[i] != 0xFF:
                    ver_bytes.append(res_data[i])

            if len(ver_bytes) > 0:
                ver_hex = ' '.join([f'{b:02X}' for b in ver_bytes])
                ver_ascii = ''.join([chr(b) if 32 <= b < 127 else '.' for b in ver_bytes])
                print(f"[PASS] 软件版本号读取成功(HEX): {ver_hex}")
                print(f"[INFO] 软件版本号(ASCII): {ver_ascii}")
                print(f"[INFO] 软件版本号长度: {len(ver_bytes)} 字节")
                return ver_ascii

    print("[ERROR] 软件版本号解析失败")
    return None


def read_supply_voltage(DevHandle, LINIndex):
    print("\n========== 读取供电电压 ==========")

    UDSAddr = LIN_UDS_ADDR()
    UDSAddr.ReqID = 0x3C
    UDSAddr.ResID = 0x3D
    UDSAddr.NAD = 0x6F
    UDSAddr.CheckType = 0
    UDSAddr.STmin = 10

    req_data = (c_ubyte * 3)(
        0x22, 0xF0, 0x04
    )

    print("[INFO] 发送供电电压读取请求...")
    print(f"    帧ID=0x3C, NAD=0x6F, SID=0x22, DID=0xF004")

    res_data = (c_ubyte * 256)()
    ret = LIN_UDS_Request(DevHandle, LINIndex, byref(UDSAddr), req_data, 3)
    if ret < 0:
        print(f"[ERROR] LIN UDS请求失败，错误码: {ret}")
        return None

    time.sleep(0.1)

    ret = LIN_UDS_Response(DevHandle, LINIndex, byref(UDSAddr), res_data, 2000)
    if ret < 0:
        print(f"[ERROR] LIN UDS响应超时或失败，错误码: {ret}")
        print("[FAIL] 供电电压读取失败 - 无响应")
        return None

    print(f"[INFO] 收到供电电压响应，长度: {ret}")
    print("    响应数据: ", end='')
    for i in range(min(ret, 8)):
        print(f"0x{res_data[i]:02X} ", end='')
    print("")

    if ret >= 1:
        if res_data[0] == 0x7F:
            print(f"[FAIL] 供电电压读取失败 - Negative Response")
            if ret >= 3:
                print(f"    服务ID: 0x{res_data[1]:02X}, 错误码: 0x{res_data[2]:02X}")
            return None
        elif res_data[0] == 0x62 and ret >= 4:
            raw_value = res_data[3]
            voltage = raw_value * 0.1
            print(f"[PASS] 供电电压读取成功 - 原始值: 0x{raw_value:02X} ({raw_value})")
            print(f"[INFO] 供电电压: {voltage:.1f}V")
            if 11.0 <= voltage <= 12.0:
                print(f"[PASS] 供电电压校验通过 (11V ≤ {voltage:.1f}V ≤ 12V)")
            else:
                print(f"[FAIL] 供电电压校验失败 ({voltage:.1f}V 不在 11V~12V 范围内)")
            return voltage

    print("[ERROR] 供电电压解析失败")
    return None


def read_fault_signal(DevHandle, LINIndex):
    print("\n========== 读取故障信号 ==========")
    print("[INFO] 以10ms间隔读取PID=0x14从机帧, 共100次, 检测故障位")

    LINOutMsg = (LIN_EX_MSG * 256)()
    LINMsg = LIN_EX_MSG()
    LINMsg.MsgType = LIN_EX_MSG_TYPE_MR
    LINMsg.Timestamp = 0
    LINMsg.PID = 0x14
    LINMsg.CheckType = LIN_EX_CHECK_STD

    fault_flags = 0
    read_count = 0
    fault_descriptions = {
        0: "雷达硬件检测",
        1: "天线射频检测",
        4: "LIN通信状态检测"
    }

    for i in range(100):
        ret = LIN_EX_MasterSync(DevHandle, LINIndex, byref(LINMsg), byref(LINOutMsg), 1)
        if ret == 1 and LINOutMsg[0].DataLen > 0:
            read_count += 1
            first_byte = LINOutMsg[0].Data[0]
            if first_byte != 0:
                fault_flags |= first_byte
        time.sleep(0.01)

    print(f"[INFO] 成功读取: {read_count}/100 次")
    if fault_flags > 0:
        print(f"[FAIL] 检测到故障信号 - 故障字节: 0x{fault_flags:02X}")
        for bit, desc in fault_descriptions.items():
            if fault_flags & (1 << bit):
                print(f"    bit{bit}: {desc} - 故障")
    else:
        print(f"[PASS] 无故障信号 - 故障字节: 0x00")

    return fault_flags


def read_sn_number(DevHandle, LINIndex):
    print("\n========== 读取雷达SN号 ==========")

    UDSAddr = LIN_UDS_ADDR()
    UDSAddr.ReqID = 0x3C
    UDSAddr.ResID = 0x3D
    UDSAddr.NAD = 0x6F
    UDSAddr.CheckType = 0
    UDSAddr.STmin = 10

    req_data = (c_ubyte * 3)(
        0x22, 0xF1, 0x00
    )

    print("[INFO] 发送SN号读取请求...")
    print(f"    帧ID=0x3C, NAD=0x6F, SID=0x22, DID=0xF100")

    res_data = (c_ubyte * 256)()
    ret = LIN_UDS_Request(DevHandle, LINIndex, byref(UDSAddr), req_data, 3)
    if ret < 0:
        print(f"[ERROR] LIN UDS请求失败，错误码: {ret}")
        return None

    time.sleep(0.1)

    ret = LIN_UDS_Response(DevHandle, LINIndex, byref(UDSAddr), res_data, 2000)
    if ret < 0:
        print(f"[ERROR] LIN UDS响应超时或失败，错误码: {ret}")
        print("[FAIL] SN号读取失败 - 无响应")
        return None

    print(f"[INFO] 收到SN号响应，长度: {ret}")
    print("    响应数据: ", end='')
    for i in range(min(ret, 32)):
        print(f"0x{res_data[i]:02X} ", end='')
    print("")

    if ret >= 1:
        if res_data[0] == 0x7F:
            print(f"[FAIL] SN号读取失败 - Negative Response")
            if ret >= 3:
                print(f"    服务ID: 0x{res_data[1]:02X}, 错误码: 0x{res_data[2]:02X}")
            return None
        elif res_data[0] == 0x62 and ret >= 4:
            sn_bytes = []
            for i in range(3, min(3 + 23, ret)):
                if res_data[i] != 0xFF:
                    sn_bytes.append(res_data[i])

            if len(sn_bytes) > 0:
                sn_hex = ' '.join([f'{b:02X}' for b in sn_bytes])
                sn_ascii = ''.join([chr(b) if 32 <= b < 127 else '.' for b in sn_bytes])
                print(f"[PASS] SN号读取成功(HEX): {sn_hex}")
                print(f"[INFO] SN号(ASCII): {sn_ascii}")
                print(f"[INFO] SN号长度: {len(sn_bytes)} 字节")
                return sn_ascii

    print("[ERROR] SN号解析失败")
    return None


def customer_mode_config(DevHandle, LINIndex):
    print("\n========== 客户模式配置 ==========")
    print("[INFO] 必须在唤醒报文结束后2秒内完成模式配置")

    print("[INFO] 步骤1: 发送唤醒报文(PID=0x14), 10帧, 间隔10ms")
    if not send_wakeup_frames(DevHandle, LINIndex, count=10, interval_ms=10):
        print("[ERROR] 唤醒报文发送失败")
        return False

    print("[INFO] 步骤2: 发送客户模式配置请求...")
    UDSAddr = LIN_UDS_ADDR()
    UDSAddr.ReqID = 0x3C
    UDSAddr.ResID = 0x3D
    UDSAddr.NAD = 0x6F
    UDSAddr.CheckType = 0
    UDSAddr.STmin = 10

    req_data = (c_ubyte * 2)(
        0x10, 0x01
    )

    print(f"    帧ID=0x3C, NAD=0x6F, 数据: 0x10 0x01")

    res_data = (c_ubyte * 256)()
    ret = LIN_UDS_Request(DevHandle, LINIndex, byref(UDSAddr), req_data, 2)
    if ret < 0:
        print(f"[ERROR] LIN UDS请求失败，错误码: {ret}")
        return False

    time.sleep(0.1)

    ret = LIN_UDS_Response(DevHandle, LINIndex, byref(UDSAddr), res_data, 2000)
    if ret < 0:
        print(f"[ERROR] LIN UDS响应超时或失败，错误码: {ret}")
        print("[FAIL] 客户模式配置失败 - 无响应")
        return False

    print(f"[INFO] 收到客户模式配置响应，长度: {ret}")
    print("    响应数据: ", end='')
    for i in range(min(ret, 8)):
        print(f"0x{res_data[i]:02X} ", end='')
    print("")

    if ret >= 1:
        if res_data[0] == 0x50:
            print("[PASS] 客户模式配置成功 - Positive Response (0x50)")
            return True
        elif res_data[0] == 0x7F:
            print(f"[FAIL] 客户模式配置失败 - Negative Response")
            if ret >= 3:
                print(f"    服务ID: 0x{res_data[1]:02X}, 错误码: 0x{res_data[2]:02X}")
            return False

    print(f"[FAIL] 客户模式配置响应格式异常")
    return False


def run_fct_test_sequence():
    print("=" * 60)
    print("雷达FCT模式测试程序")
    print("=" * 60)

    DevHandles = None
    DevHandle = None

    try:
        DevHandles, DevHandle = init_device()
        if DevHandle is None:
            return None

        if not init_lin_master(DevHandle, LIN_CHANNEL, LIN_BAUDRATE):
            return None

        print("\n========== 步骤1: 进入FCT模式 ==========")
        print("[INFO] MCU复位: 发送唤醒报文(PID=0x14), 400帧, 间隔10ms")
        if not send_wakeup_frames(DevHandle, LIN_CHANNEL, count=400, interval_ms=10):
            print("[ERROR] 唤醒报文发送失败")
            return None

        print("[INFO] 等待4秒确保雷达射频启动...")
        time.sleep(4)

        print("[INFO] 必须在唤醒结束后2秒内进行FCT模式配置")
        print("[INFO] 开始计时...")
        fct_start_time = time.time()
        fct_enter_success = enter_fct_mode_uds(DevHandle, LIN_CHANNEL)
        fct_elapsed = time.time() - fct_start_time
        print(f"[INFO] FCT模式配置完成，耗时: {fct_elapsed:.3f}秒")
        if fct_elapsed > 2.0:
            print(f"[WARNING] FCT配置超时({fct_elapsed:.3f}s > 2s)，可能导致配置失败")

        if not fct_enter_success:
            print("[ERROR] FCT模式进入失败，测试终止")
            result = FCT_TEST_RESULT()
            result.enter_fct_success = False
            result.error_message = b"FCT mode entry failed"
            return result

        print("\n========== 步骤2: 读取内部软件版本号 ==========")
        sw_version = read_software_version(DevHandle, LIN_CHANNEL)
        sw_version_read = sw_version is not None

        print("\n========== 步骤3: 读取供电电压 ==========")
        voltage = read_supply_voltage(DevHandle, LIN_CHANNEL)
        voltage_read = voltage is not None

        print("\n========== 步骤4: 读取故障信号 ==========")
        fault_flags = read_fault_signal(DevHandle, LIN_CHANNEL)
        fault_check = (fault_flags == 0)

        print("\n========== 步骤5: 读取雷达SN号 ==========")
        sn_value = read_sn_number(DevHandle, LIN_CHANNEL)
        sn_read = sn_value is not None

        print("\n========== 步骤6: 客户模式配置 ==========")
        customer_mode_success = customer_mode_config(DevHandle, LIN_CHANNEL)

        print("\n" + "=" * 60)
        print("FCT测试结果汇总")
        print("=" * 60)
        print(f"  1.进入FCT模式:    {'[PASS]' if fct_enter_success else '[FAIL]'}")
        print(f"  2.软件版本号:     {'[PASS]' if sw_version_read else '[FAIL]'}", end='')
        if sw_version:
            print(f"  {sw_version}")
        else:
            print("")
        print(f"  3.供电电压:       {'[PASS]' if voltage_read else '[FAIL]'}", end='')
        if voltage is not None:
            print(f"  {voltage:.1f}V", end='')
            if 11.0 <= voltage <= 12.0:
                print(" [PASS]")
            else:
                print(" [FAIL]")
        else:
            print("")
        print(f"  4.故障信号:       {'[PASS]' if fault_check else '[FAIL]'}", end='')
        if fault_flags > 0:
            print(f"  故障字节: 0x{fault_flags:02X}")
        else:
            print("  无故障")
        print(f"  5.SN号读取:       {'[PASS]' if sn_read else '[FAIL]'}", end='')
        if sn_value:
            print(f"  {sn_value}")
        else:
            print("")
        print(f"  6.客户模式配置:   {'[PASS]' if customer_mode_success else '[FAIL]'}")
        print("=" * 60)

        result = FCT_TEST_RESULT()
        result.enter_fct_success = fct_enter_success
        result.sw_version_read = sw_version_read
        result.voltage_read = voltage_read
        result.fault_check = fault_check
        result.sn_read = sn_read
        result.customer_mode_success = customer_mode_success
        if sw_version:
            vb = sw_version.encode('ascii') if isinstance(sw_version, str) else bytes(sw_version)
            result.sw_version = vb[:64].ljust(64, b'\x00')
        if voltage is not None:
            result.voltage_value = voltage
        result.fault_flags = fault_flags
        if sn_value:
            sb = sn_value.encode('ascii') if isinstance(sn_value, str) else bytes(sn_value)
            result.sn_value = sb[:32].ljust(32, b'\x00')

        return result

    except Exception as e:
        print(f"\n[ERROR] 程序异常: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

    finally:
        if DevHandle is not None and DevHandles is not None:
            USB_CloseDevice(DevHandle)
            print("\n[OK] 设备已关闭")


if __name__ == "__main__":
    result = run_fct_test_sequence()
    if result:
        print("\n测试完成")
    else:
        print("\n测试失败")
        exit(1)
