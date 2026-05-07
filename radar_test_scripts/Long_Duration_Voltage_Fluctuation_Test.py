import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "examples", "Python", "USB2LIN"))

from power_contrl import ITECH_IT6121B
from ctypes import *
import platform
import time
import datetime

SCRIPT_DESCRIPTION = """
============================================================
脚本功能: 雷达长时间电压波动测试
测试流程:
  1. 初始化LIN设备，解析LDF文件
  2. 开启程控电源，设置限流4A
  3. 发送KickSnsrDetnEnb_l=1使能雷达
  4. LIN调度表预热3秒
  5. 执行电压序列测试（总时长15小时）:
     - 步骤1: 13.5V 持续3小时
     - 步骤2: 9.0V 持续3小时
     - 步骤3: 13.5V 持续3小时
     - 步骤4: 16.0V 持续3小时
     - 步骤5: 12.0V 持续3小时
  6. 实时监控:
     - 每秒检查雷达状态
     - 每30秒记录当前电压和雷达状态
  7. 测试完成后自动断电并输出测试结果
  8. 异常处理: 手动Ctrl+C或程序异常时安全关闭电源
============================================================
"""

SERIAL_PORT = "COM25"
BAUDRATE = 115200
TIMEOUT = 1

from usb_device import *
from ldf_parser import *
from usb2lin_ex import *

LIN1 = 0
LDF_FILE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "20250627-jh1-B_SUV-LHZCU_LIN8_V3.1.ldf").encode('ascii')
script_name = os.path.basename(__file__).replace('.py', '')
timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
LIN_LOG_FILE = f"{script_name}_lin_radar_monitor_{timestamp}.log"

VOLTAGE_SEQUENCE = [
    (13.5, 3 * 3600),
    (9.0, 3 * 3600),
    (13.5, 3 * 3600),
    (16.0, 3 * 3600),
    (12.0, 3 * 3600)
]

CURRENT_LIMIT = 4.0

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
    ps = ITECH_IT6121B(SERIAL_PORT, BAUDRATE, TIMEOUT)
    ps.set_log_file(LIN_LOG_FILE)
    radar_status_normal = True
    fail_time = None
    fail_reason = None

    try:
        DevHandles, MasterLDFHandle = init_lin_device()
        if MasterLDFHandle is None:
            print("[ERROR] LIN设备初始化失败，程序退出")
            return

        ps.connect()
        ps.set_current(CURRENT_LIMIT)
        ps.log(f"[OK] 限流值设置为 {CURRENT_LIMIT}A")
        ps.output_on()
        log_error("[OK] 电源已开启")

        log_error("[OK] 发送 KickSnsrDetnEnb_l = 1")
        if not send_kicksnsr_enable(MasterLDFHandle):
            print("[ERROR] 发送KickSnsrDetnEnb_l失败，程序退出")
            return

        log_error("[OK] LIN调度表预热 3 秒...")
        loop_lin_schedule_no_log(MasterLDFHandle, 3)
        log_error("[OK] 预热完成，开始电压测试")

        total_duration = sum(duration for _, duration in VOLTAGE_SEQUENCE)
        total_hours = total_duration / 3600
        ps.log(f"[TIME] 总测试时长: {total_hours:.1f} 小时")

        total_steps = len(VOLTAGE_SEQUENCE)
        for step_idx, (target_v, duration_s) in enumerate(VOLTAGE_SEQUENCE, 1):
            ps.set_voltage(target_v)
            time.sleep(2)
            actual_v = ps.read_actual_voltage()
            ps.log(f"[STEP] 步骤 {step_idx}/{total_steps}: 设置电压 {target_v}V，实际输出 {actual_v:.3f}V，持续 {duration_s/3600:.1f} 小时")
            log_error(f"[STEP] 电压 {step_idx}/{total_steps}: {target_v}V")

            # 每个电压步骤开始时打印一次雷达详细状态
            check_radar_status(MasterLDFHandle, print_detail=True)

            start_time = time.time()
            end_time = start_time + duration_s
            last_log_time = 0
            last_radar_check_time = 0
            last_radar_normal = True

            while time.time() < end_time:
                current_time = time.time()
                remaining = int(end_time - current_time)
                h = remaining // 3600
                m = (remaining % 3600) // 60
                s = remaining % 60

                if current_time - last_radar_check_time >= 1:
                    last_radar_normal, reason = check_radar_status(MasterLDFHandle, print_detail=False)
                    if not last_radar_normal:
                        radar_status_normal = False
                        if fail_time is None:
                            fail_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                            fail_reason = reason
                    last_radar_check_time = current_time

                if current_time - last_log_time >= 30:
                    try:
                        current_v = ps.read_actual_voltage()
                        radar_info = "雷达正常" if last_radar_normal else "雷达异常"
                        ps.log(f"[COUNTDOWN] 步骤 {step_idx} 剩余 {h:02d}:{m:02d}:{s:02d}，电压 {current_v:.3f}V | {radar_info}")
                        last_log_time = current_time
                    except Exception as e:
                        ps.log(f"[ERROR] 读取电压失败: {str(e)}")

                time.sleep(0.1)

        ps.log("[OK] 所有电压时序执行完成！")

        if radar_status_normal:
            log_error("[PASS] 测试通过")
            print("\n" + "="*50)
            print("测试结果: PASS")
            print("="*50)
        else:
            log_error(f"[FAIL] 异常时间: {fail_time}")
            log_error(f"[FAIL] 异常原因: {fail_reason}")
            print("\n" + "="*50)
            print(f"测试结果: FAIL")
            print(f"异常时间: {fail_time}")
            print(f"异常原因: {fail_reason}")
            print("="*50)

    except KeyboardInterrupt:
        ps.log("\n[WARNING] 检测到手动终止，执行安全关闭...")
        log_error("[WARNING] 用户手动终止测试")
    except Exception as e:
        ps.log(f"[ERROR] 程序异常: {str(e)}")
        ps.output_off()
        log_error(f"[ERROR] 程序异常: {str(e)}")
    finally:
        # 恢复12V正常供电
        try:
            ps.output_on()
            ps.set_voltage(12.0)
            time.sleep(1)
            actual_v = ps.read_actual_voltage()
            ps.log(f"[OK] 测试结束，恢复12V正常供电，实际输出 {actual_v:.3f}V")
            log_error(f"[OK] 测试结束，恢复12V正常供电")
        except Exception as e:
            ps.log(f"[ERROR] 恢复12V供电失败: {str(e)}")
            log_error(f"[ERROR] 恢复12V供电失败: {str(e)}")
        
        # 直接关闭串口，不调用ps.close()（因为close会调用output_off把电压设为0）
        try:
            if ps.is_connected:
                ps.ser.close()
                ps.is_connected = False
                ps.log("[OK] 串口已关闭")
        except Exception as e:
            ps.log(f"[ERROR] 关闭串口失败: {str(e)}")
        
        if MasterLDFHandle is not None:
            LDF_Release(c_uint64(MasterLDFHandle))
        if DevHandles is not None:
            USB_CloseDevice(DevHandles[0])

if __name__ == "__main__":
    main()