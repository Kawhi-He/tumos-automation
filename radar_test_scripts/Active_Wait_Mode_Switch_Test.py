import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "examples", "Python", "USB2LIN"))

from ctypes import *
import platform
import time
import datetime

SCRIPT_DESCRIPTION = """
============================================================
脚本功能: 雷达激活-等待模式切换测试
测试流程:
  1. 初始化LIN设备，解析LDF文件
  2. 循环测试(达到设定时间前无限循环):
     - 发送KickSnsrDetnEnb_l=0
     - 立即发送KickSnsrDetnEnb_l=1
     - 监控雷达状态是否正常
     - 雷达工作10秒，期间持续监控状态
     - 若状态异常则报错退出
  3. 到达设定时间后自动停止并输出测试结果
  4. 异常处理: 手动Ctrl+C或程序异常时安全关闭
============================================================
"""
TIMEOUT = 1

from usb_device import *
from ldf_parser import *
from usb2lin_ex import *

LIN1 = 0
TEST_DURATION_MINUTES = 2
LDF_FILE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "20250627-jh1-B_SUV-LHZCU_LIN8_V3.1.ldf").encode('ascii')
script_name = os.path.basename(__file__).replace('.py', '')
timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
LIN_LOG_FILE = f"{script_name}_lin_radar_monitor_{timestamp}.log"

RADAR_WORK_DURATION = 10
ACTIVATION_WAIT = 1  # 激活后等待时间（秒）

def log_error(msg):
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_msg = f"[{timestamp}] {msg}"
    print(log_msg)
    sys.stdout.flush()
    try:
        with open(LIN_LOG_FILE, "a", encoding="utf-8") as f:
            f.write(log_msg + "\n")
            f.flush()
    except Exception as e:
        print(f"[ERROR] 写入雷达日志失败: {str(e)}")

def init_lin_device():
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

    MasterLDFHandle = LDF_ParserFile(DevHandles[0], LIN1, LIN_EX_MASTER, LDF_FILE_PATH)
    if MasterLDFHandle == 0:
        print("[ERROR] 解析LDF文件失败")
        USB_CloseDevice(DevHandles[0])
        return None, None
    print("[OK] LDF文件解析成功")

    return DevHandles, MasterLDFHandle

def send_kicksnsr_disable(MasterLDFHandle):
    ret = LDF_SetSignalValue(c_uint64(MasterLDFHandle), b"LHZCU_LHZCULIN8_FrP00", b"KickSnsrDetnEnb_l", c_double(0))
    if ret == LDF_PARSER_OK:
        log_error("[OK] KickSnsrDetnEnb_l = 0")
        return True
    else:
        log_error(f"[ERROR] 设置 KickSnsrDetnEnb_l 失败，错误码: {ret}")
        return False

def send_kicksnsr_enable(MasterLDFHandle):
    ret = LDF_SetSignalValue(c_uint64(MasterLDFHandle), b"LHZCU_LHZCULIN8_FrP00", b"KickSnsrDetnEnb_l", c_double(1))
    if ret == LDF_PARSER_OK:
        log_error("[OK] KickSnsrDetnEnb_l = 1")
        return True
    else:
        log_error(f"[ERROR] 设置 KickSnsrDetnEnb_l 失败，错误码: {ret}")
        return False

def loop_lin_schedule_no_log(MasterLDFHandle, duration_s):
    start_time = time.time()
    while time.time() - start_time < duration_s:
        LDF_ExeSchToBus(c_uint64(MasterLDFHandle), b"FM_Normal_LHZCU_LIN8", 1)
        LDF_ExeFrameToBus(c_uint64(MasterLDFHandle), b"KickSnsr_LHZCULIN8_FrP01", 1)
        time.sleep(0.1)

def check_radar_status(MasterLDFHandle, print_detail=True):
    ret = LDF_ExeSchToBus(c_uint64(MasterLDFHandle), b"FM_Normal_LHZCU_LIN8", 1)
    if ret != LDF_PARSER_OK:
        return False, f"执行调度表失败，错误码: {ret}"

    ret_kick = LDF_ExeFrameToBus(c_uint64(MasterLDFHandle), b"KickSnsr_LHZCULIN8_FrP01", 1)
    if ret_kick != LDF_PARSER_OK:
        return False, f"读取KickSnsr报文失败，错误码: {ret_kick}"

    ValueStr = (c_char * 64)()
    
    # 获取所有雷达状态
    status_info = {}

    # 踢人检测状态 (Kick Detection Status)
    LDF_GetSignalValueStr(c_uint64(MasterLDFHandle), b"KickSnsr_LHZCULIN8_FrP01", b"KickSnsrKickDetnSts_l", ValueStr)
    status_info["KickSnsrKickDetnSts_l"] = bytes(ValueStr.value).decode('ascii')

    # 故障状态
    LDF_GetSignalValueStr(c_uint64(MasterLDFHandle), b"KickSnsr_LHZCULIN8_FrP01", b"KickSnsrDfct_l", ValueStr)
    status_info["KickSnsrDfct_l"] = bytes(ValueStr.value).decode('ascii')

    # 电气故障状态
    LDF_GetSignalValueStr(c_uint64(MasterLDFHandle), b"KickSnsr_LHZCULIN8_FrP01", b"KickSnsrEleDfct_l", ValueStr)
    status_info["KickSnsrEleDfct_l"] = bytes(ValueStr.value).decode('ascii')

    # LIN响应错误
    LDF_GetSignalValueStr(c_uint64(MasterLDFHandle), b"KickSnsr_LHZCULIN8_FrP01", b"KickSnsrLINRespErr_l", ValueStr)
    status_info["KickSnsrLINRespErr_l"] = bytes(ValueStr.value).decode('ascii')

    # 过压状态
    LDF_GetSignalValueStr(c_uint64(MasterLDFHandle), b"KickSnsr_LHZCULIN8_FrP01", b"KickSnsrOvrvltg_l", ValueStr)
    status_info["KickSnsrOvrvltg_l"] = bytes(ValueStr.value).decode('ascii')

    # 播放保护状态
    LDF_GetSignalValueStr(c_uint64(MasterLDFHandle), b"KickSnsr_LHZCULIN8_FrP01", b"KickSnsrPlayProtn_l", ValueStr)
    status_info["KickSnsrPlayProtn_l"] = bytes(ValueStr.value).decode('ascii')

    # 主状态
    LDF_GetSignalValueStr(c_uint64(MasterLDFHandle), b"KickSnsr_LHZCULIN8_FrP01", b"KickSnsrSts_l", ValueStr)
    status_info["KickSnsrSts_l"] = bytes(ValueStr.value).decode('ascii')

    # 欠压状态
    LDF_GetSignalValueStr(c_uint64(MasterLDFHandle), b"KickSnsr_LHZCULIN8_FrP01", b"KickSnsrUndrvltg_l", ValueStr)
    status_info["KickSnsrUndrvltg_l"] = bytes(ValueStr.value).decode('ascii')
    
    # 状态映射表（根据LDF定义的logical value）
    status_mapping = {
        "KickSnsrSts_l": {
            "name": "主状态",
            "normal": ["KickSnsrSts_l_1__Actived"],
            "abnormal": ["KickSnsrSts_l_0__Not_Active"]
        },
        "KickSnsrDfct_l": {
            "name": "故障状态",
            "normal": ["KickSnsrDfct_l_0_Normal"],
            "abnormal": ["KickSnsrDfct_l_1_Fault"]
        },
        "KickSnsrKickDetnSts_l": {
            "name": "脚踢检测状态",
            "normal": ["KickSnsrKickDetnSts_l_0__0No_Kick"],
            "abnormal": ["KickSnsrKickDetnSts_l_1__1Kick"]
        },
        "KickSnsrEleDfct_l": {
            "name": "电气故障状态",
            "normal": ["KickSnsrEleDfct_l_0_Normal"],
            "abnormal": ["KickSnsrEleDfct_l_1_Fault"]
        },
        "KickSnsrLINRespErr_l": {
            "name": "LIN响应错误",
            "normal": ["KickSnsrLINRespErr_l_0_Normal"],
            "abnormal": ["KickSnsrLINRespErr_l_1_Fault"]
        },
        "KickSnsrOvrvltg_l": {
            "name": "过压状态",
            "normal": ["KickSnsrOvrvltg_l_0_Normal"],
            "abnormal": ["KickSnsrOvrvltg_l_1_Fault"]
        },
        "KickSnsrPlayProtn_l": {
            "name": "播放保护状态",
            "normal": ["KickSnsrPlayProtn_l_0_Off", "KickSnsrPlayProtn_l_1_On"],
            "abnormal": []
        },
        "KickSnsrUndrvltg_l": {
            "name": "欠压状态",
            "normal": ["KickSnsrUndrvltg_l_0_Normal"],
            "abnormal": ["KickSnsrUndrvltg_l_1_Fault"]
        }
    }
    
    # 根据参数决定是否打印详细状态信息
    if print_detail:
        # 打印状态信息
        log_error("[INFO] 雷达状态详细信息:")
        all_normal = True
        
        # 按照图片中的顺序显示状态
        status_order = [
            "KickSnsrKickDetnSts_l",
            "KickSnsrDfct_l",
            "KickSnsrEleDfct_l",
            "KickSnsrLINRespErr_l",
            "KickSnsrOvrvltg_l",
            "KickSnsrPlayProtn_l",
            "KickSnsrSts_l",
            "KickSnsrUndrvltg_l"
        ]
        
        for key in status_order:
            if key in status_info:
                value = status_info[key]
                mapping = status_mapping[key]
                status_name = mapping["name"]
                
                # 检查是否正常
                is_normal = False
                for normal_val in mapping["normal"]:
                    if normal_val in value:
                        is_normal = True
                        break
                
                # 检查是否异常
                is_abnormal = False
                for abnormal_val in mapping["abnormal"]:
                    if abnormal_val in value:
                        is_abnormal = True
                        break
                
                # 显示状态
                if is_normal:
                    # 绿色对号 (使用ASCII字符)
                    log_error(f"[INFO]   [OK] {key}: {value} (正常)")
                elif is_abnormal:
                    # 红色× (使用ASCII字符)
                    log_error(f"[INFO]   [ERROR] {key}: {value} (异常)")
                    all_normal = False
                else:
                    # 黄色问号 (使用ASCII字符)
                    log_error(f"[INFO]   [?] {key}: {value} (未知)")
    
    # 检查主要状态
    if "KickSnsrDfct_l_1_Fault" in status_info["KickSnsrDfct_l"]:
        return False, f"KickSnsr故障: FAULT={status_info['KickSnsrDfct_l']}"
    if "KickSnsrSts_l_0__Not_Active" in status_info["KickSnsrSts_l"]:
        return False, f"KickSnsr异常: STS={status_info['KickSnsrSts_l']}"

    return True, None

def main():
    print(SCRIPT_DESCRIPTION)
    DevHandles = None
    MasterLDFHandle = None
    radar_status_normal = True
    fail_time = None
    fail_reason = None
    cycle_count = 0
    test_start_time = time.time()
    test_end_time = test_start_time + TEST_DURATION_MINUTES * 60

    try:
        DevHandles, MasterLDFHandle = init_lin_device()
        if MasterLDFHandle is None:
            fail_reason = "LIN设备初始化失败"
            fail_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print("[ERROR] LIN设备初始化失败，程序退出")
            return

        log_error("[OK] LIN设备初始化完成")

        while True:
            if time.time() >= test_end_time:
                log_error(f"[OK] 测试时间达到 {TEST_DURATION_MINUTES} 分钟，测试结束")
                break

            cycle_count += 1
            log_error(f"[CYCLE] 第 {cycle_count} 次循环开始")

            log_error("[OK] 发送 KickSnsrDetnEnb_l = 0")
            if not send_kicksnsr_disable(MasterLDFHandle):
                print("[ERROR] 发送KickSnsrDetnEnb_l=0失败，程序退出")
                return

            log_error("[OK] 执行LIN调度表...")
            loop_lin_schedule_no_log(MasterLDFHandle, 1)

            log_error("[OK] 检查雷达状态是否为 Not_Active...")
            radar_normal, reason = check_radar_status(MasterLDFHandle)
            if radar_normal:
                log_error("[FAIL] 雷达状态异常：KickSnsrDetnEnb_l=0后状态不是Not_Active")
                fail_reason = "KickSnsrDetnEnb_l=0后状态不是Not_Active"
                fail_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                print("\n" + "="*50)
                print(f"测试结果: FAIL")
                print(f"异常时间: {fail_time}")
                print(f"异常原因: {fail_reason}")
                print("="*50)
                break
            else:
                log_error("[OK] 验证通过：KickSnsrDetnEnb_l=0后雷达状态为Not_Active")

            log_error("[OK] 立即发送 KickSnsrDetnEnb_l = 1")
            if not send_kicksnsr_enable(MasterLDFHandle):
                print("[ERROR] 发送KickSnsrDetnEnb_l=1失败，程序退出")
                return

            log_error(f"[OK] 循环执行LIN调度表 {ACTIVATION_WAIT} 秒让雷达完成激活...")
            loop_lin_schedule_no_log(MasterLDFHandle, ACTIVATION_WAIT)

            log_error("[OK] 监控雷达状态是否正常...")
            radar_normal, reason = check_radar_status(MasterLDFHandle)
            if not radar_normal:
                radar_status_normal = False
                if fail_time is None:
                    fail_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    fail_reason = reason
                log_error(f"[FAIL] 雷达异常: {reason}")
                print("\n" + "="*50)
                print(f"测试结果: FAIL")
                print(f"异常时间: {fail_time}")
                print(f"异常原因: {fail_reason}")
                print("="*50)
                break
            else:
                log_error("[OK] 雷达状态正常")

            log_error(f"[OK] 雷达工作 {RADAR_WORK_DURATION} 秒，期间持续监控状态...")
            check_radar_status(MasterLDFHandle, print_detail=True)
            start_time = time.time()
            end_time = start_time + RADAR_WORK_DURATION
            while time.time() < end_time:
                radar_normal, reason = check_radar_status(MasterLDFHandle, print_detail=False)
                if not radar_normal:
                    radar_status_normal = False
                    if fail_time is None:
                        fail_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        fail_reason = reason
                    log_error(f"[FAIL] 雷达异常: {reason}")
                    print("\n" + "="*50)
                    print(f"测试结果: FAIL")
                    print(f"异常时间: {fail_time}")
                    print(f"异常原因: {fail_reason}")
                    print("="*50)
                    break
                time.sleep(1)
            
            if not radar_status_normal:
                break

            log_error("[OK] 本次循环完成，雷达工作正常")
            time.sleep(0.5)

    except KeyboardInterrupt:
        fail_reason = "用户手动终止"
        fail_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_error("\n[WARNING] 用户手动终止测试")
    except Exception as e:
        fail_reason = f"程序异常: {str(e)}"
        fail_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_error(f"[ERROR] 程序异常: {str(e)}")
    finally:
        if MasterLDFHandle is not None:
            LDF_Release(c_uint64(MasterLDFHandle))
        if DevHandles is not None:
            USB_CloseDevice(DevHandles[0])

        elapsed_minutes = (time.time() - test_start_time) / 60
        print("\n" + "="*50)
        print(f"测试时间: {elapsed_minutes:.1f} 分钟")
        print(f"循环次数: {cycle_count}")
        if fail_reason is None:
            print(f"测试结果: PASS")
        else:
            print(f"测试结果: FAIL")
            print(f"异常时间: {fail_time}")
            print(f"异常原因: {fail_reason}")
        print("="*50)

if __name__ == "__main__":
    main()