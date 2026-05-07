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
脚本功能: 长期监控误脚踢信号测试（含周期上下电）
测试流程:
  1. 初始化LIN设备，解析LDF文件
  2. 开启程控电源供电(12V)，限流4A
  3. 发送KickSnsrDetnEnb_l=1使能雷达（发送两次）
  4. 每5分钟为一轮，循环执行:
     a. 持续监控脚踢信号(5分钟)
        - 理论上不应出现脚踢信号，若出现则记录误脚踢
     b. 执行上下电操作(断电3s -> 上电 -> 等待稳定5s -> 重新使能雷达)
  5. 记录每次误脚踢的时间和次数，log记录详细
  6. 异常处理: 手动Ctrl+C或程序异常时恢复12V供电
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

VOLTAGE = 12.0
CURRENT_LIMIT = 4.0
MONITOR_DURATION = 300
TOTAL_TEST_DURATION_MINUTES = 60 * 20  # 60分钟 * 60小时
MONITOR_INTERVAL = 0.02
POWER_OFF_DURATION = 3
POWER_ON_SETTLE = 5

false_kick_events = []

def log_error(msg):
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
    log_msg = f"[{ts}] {msg}"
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
        log_error("[OK] KickSnsrDetnEnb_l = 1 已发送")
        return True
    else:
        log_error(f"[ERROR] 设置 KickSnsrDetnEnb_l 失败，错误码: {ret}")
        return False

def read_kick_status(MasterLDFHandle):
    ret = LDF_ExeSchToBus(c_uint64(MasterLDFHandle), b"FM_Normal_LHZCU_LIN8", 1)
    if ret != LDF_PARSER_OK:
        return None, f"执行调度表失败，错误码: {ret}"

    ret_kick = LDF_ExeFrameToBus(c_uint64(MasterLDFHandle), b"KickSnsr_LHZCULIN8_FrP01", 1)
    if ret_kick != LDF_PARSER_OK:
        return None, f"读取KickSnsr报文失败，错误码: {ret_kick}"

    ValueStr = (c_char * 64)()

    status_info = {}

    LDF_GetSignalValueStr(c_uint64(MasterLDFHandle), b"KickSnsr_LHZCULIN8_FrP01", b"KickSnsrKickDetnSts_l", ValueStr)
    status_info["KickSnsrKickDetnSts_l"] = bytes(ValueStr.value).decode('ascii')

    LDF_GetSignalValueStr(c_uint64(MasterLDFHandle), b"KickSnsr_LHZCULIN8_FrP01", b"KickSnsrDfct_l", ValueStr)
    status_info["KickSnsrDfct_l"] = bytes(ValueStr.value).decode('ascii')

    LDF_GetSignalValueStr(c_uint64(MasterLDFHandle), b"KickSnsr_LHZCULIN8_FrP01", b"KickSnsrEleDfct_l", ValueStr)
    status_info["KickSnsrEleDfct_l"] = bytes(ValueStr.value).decode('ascii')

    LDF_GetSignalValueStr(c_uint64(MasterLDFHandle), b"KickSnsr_LHZCULIN8_FrP01", b"KickSnsrLINRespErr_l", ValueStr)
    status_info["KickSnsrLINRespErr_l"] = bytes(ValueStr.value).decode('ascii')

    LDF_GetSignalValueStr(c_uint64(MasterLDFHandle), b"KickSnsr_LHZCULIN8_FrP01", b"KickSnsrOvrvltg_l", ValueStr)
    status_info["KickSnsrOvrvltg_l"] = bytes(ValueStr.value).decode('ascii')

    LDF_GetSignalValueStr(c_uint64(MasterLDFHandle), b"KickSnsr_LHZCULIN8_FrP01", b"KickSnsrPlayProtn_l", ValueStr)
    status_info["KickSnsrPlayProtn_l"] = bytes(ValueStr.value).decode('ascii')

    LDF_GetSignalValueStr(c_uint64(MasterLDFHandle), b"KickSnsr_LHZCULIN8_FrP01", b"KickSnsrSts_l", ValueStr)
    status_info["KickSnsrSts_l"] = bytes(ValueStr.value).decode('ascii')

    LDF_GetSignalValueStr(c_uint64(MasterLDFHandle), b"KickSnsr_LHZCULIN8_FrP01", b"KickSnsrUndrvltg_l", ValueStr)
    status_info["KickSnsrUndrvltg_l"] = bytes(ValueStr.value).decode('ascii')

    return status_info, None

def log_status_detail(status_info):
    status_order = [
        ("KickSnsrKickDetnSts_l", "脚踢检测状态"),
        ("KickSnsrDfct_l", "故障状态"),
        ("KickSnsrEleDfct_l", "电气故障状态"),
        ("KickSnsrLINRespErr_l", "LIN响应错误"),
        ("KickSnsrOvrvltg_l", "过压状态"),
        ("KickSnsrPlayProtn_l", "播放保护状态"),
        ("KickSnsrSts_l", "主状态"),
        ("KickSnsrUndrvltg_l", "欠压状态"),
    ]
    for key, desc in status_order:
        if key in status_info:
            log_error(f"[INFO]   {desc} ({key}): {status_info[key]}")

def is_false_kick(status_info):
    if status_info is None:
        return False
    kick_sts = status_info.get("KickSnsrKickDetnSts_l", "")
    return "1Kick" in kick_sts or "Kick" in kick_sts and "No_Kick" not in kick_sts

def is_radar_fault(status_info):
    if status_info is None:
        return True
    if "KickSnsrDfct_l_1_Fault" in status_info.get("KickSnsrDfct_l", ""):
        return True
    return False

def power_cycle(ps, MasterLDFHandle, cycle_idx):
    log_error(f"[CYCLE-{cycle_idx}][POWER] 开始上下电操作: 断电{POWER_OFF_DURATION}s -> 上电 -> 等待稳定{POWER_ON_SETTLE}s -> 重新使能雷达")
    ps.set_voltage(0.0)
    time.sleep(0.5)
    ps.output_off()
    log_error(f"[CYCLE-{cycle_idx}][POWER] 电源已断开，等待 {POWER_OFF_DURATION}s ...")
    time.sleep(POWER_OFF_DURATION)
    ps.output_on()
    ps.set_voltage(VOLTAGE)
    time.sleep(1)
    actual_v = ps.read_actual_voltage()
    log_error(f"[CYCLE-{cycle_idx}][POWER] 电源已重新开启，实际输出 {actual_v:.3f}V，等待雷达稳定 {POWER_ON_SETTLE}s ...")
    time.sleep(POWER_ON_SETTLE - 1)
    actual_v = ps.read_actual_voltage()
    log_error(f"[CYCLE-{cycle_idx}][POWER] 雷达稳定后电压 {actual_v:.3f}V")
    log_error(f"[CYCLE-{cycle_idx}][POWER] 重新发送 KickSnsrDetnEnb_l=1 使能雷达")
    if not send_kicksnsr_enable(MasterLDFHandle):
        log_error(f"[CYCLE-{cycle_idx}][POWER][ERROR] 上下电后使能雷达失败!")
        return False
    log_error(f"[CYCLE-{cycle_idx}][POWER] 上下电完成，雷达已重新使能")
    return True

def monitor_phase(MasterLDFHandle, phase_name, duration_s, cycle_idx):
    global false_kick_events
    phase_start = time.time()
    phase_end = phase_start + duration_s
    kick_count_this_phase = 0
    read_count = 0
    last_kick_active = False
    first_reading_logged = False
    last_console_log_time = 0

    log_error(f"[{phase_name}] ========== 阶段开始: 循环#{cycle_idx} 监控时长={duration_s}s ==========")

    while time.time() < phase_end:
        status_info, err = read_kick_status(MasterLDFHandle)
        read_count += 1
        current_time = time.time()

        if err is not None:
            log_error(f"[{phase_name}][ERROR] 读取状态失败: {err}")
            time.sleep(MONITOR_INTERVAL)
            continue

        if not first_reading_logged:
            log_error(f"[{phase_name}] 首次读取雷达状态:")
            log_status_detail(status_info)
            first_reading_logged = True

        if is_false_kick(status_info):
            if not last_kick_active:
                kick_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
                kick_count_this_phase += 1
                false_kick_events.append({
                    "cycle": cycle_idx,
                    "phase": phase_name,
                    "time": kick_time,
                    "elapsed_s": round(current_time - phase_start, 3),
                })
                log_error(f"[{phase_name}][!!!FALSE KICK!!!] 检测到误脚踢信号! 第{kick_count_this_phase}次 | 时间={kick_time} | 阶段已运行={current_time-phase_start:.1f}s | 累计误脚踢={len(false_kick_events)}次")
                log_status_detail(status_info)
                print(f"[!!!FALSE KICK!!!] 检测到误脚踢信号! 第{kick_count_this_phase}次 | 时间={kick_time}")
                last_kick_active = True
                log_error(f"[{phase_name}][PRESERVE] 检测到误脚踢，保留现场，终止当前阶段监控")
                return "FALSE_KICK"
        else:
            if last_kick_active:
                log_error(f"[{phase_name}] 误脚踢信号消失 | 阶段已运行={current_time-phase_start:.1f}s")
                print(f"[INFO] 误脚踢信号消失 | 阶段已运行={current_time-phase_start:.1f}s")
                last_kick_active = False

        if is_radar_fault(status_info):
            log_error(f"[{phase_name}][ERROR] 雷达故障状态! Dfct={status_info.get('KickSnsrDfct_l','N/A')}")
            log_status_detail(status_info)
            return False

        if read_count % 600 == 0:
            elapsed = current_time - phase_start
            remaining = duration_s - elapsed
            kick_sts = status_info.get("KickSnsrKickDetnSts_l", "N/A")
            radar_sts = status_info.get("KickSnsrSts_l", "N/A")
            dfct_sts = status_info.get("KickSnsrDfct_l", "N/A")
            log_error(f"[{phase_name}] 周期报告: 已运行={elapsed:.0f}s 剩余={remaining:.0f}s | KickDetnSts={kick_sts} Sts={radar_sts} Dfct={dfct_sts} | 本阶段误脚踢={kick_count_this_phase}次 累计={len(false_kick_events)}次")
            print(f"[{phase_name}] 周期报告: 已运行={elapsed:.0f}s | Kick={kick_sts} | 本阶段误脚踢={kick_count_this_phase}次")

        time.sleep(MONITOR_INTERVAL)

    elapsed = time.time() - phase_start
    log_error(f"[{phase_name}] ========== 阶段结束: 循环#{cycle_idx} 实际运行={elapsed:.1f}s 本阶段误脚踢={kick_count_this_phase}次 累计={len(false_kick_events)}次 ==========")
    return True

def print_summary(test_start_time, cycle_count):
    elapsed_total = (time.time() - test_start_time) / 60
    total_false_kicks = len(false_kick_events)

    summary_lines = []
    summary_lines.append("")
    summary_lines.append("=" * 60)
    summary_lines.append("          测试结果汇总")
    summary_lines.append("=" * 60)
    summary_lines.append(f"  总测试时间: {elapsed_total:.1f} 分钟")
    summary_lines.append(f"  完成循环数: {cycle_count}")
    summary_lines.append(f"  误脚踢总次数: {total_false_kicks}")
    summary_lines.append("")

    if total_false_kicks > 0:
        summary_lines.append("  --- 误脚踢事件详细记录 ---")
        for i, evt in enumerate(false_kick_events, 1):
            summary_lines.append(f"  [{i:04d}] 循环#{evt['cycle']} | 阶段={evt['phase']} | 时间={evt['time']} | 阶段内偏移={evt['elapsed_s']}s")
        summary_lines.append("")

        from collections import Counter
        phase_counts = Counter(e["phase"] for e in false_kick_events)
        cycle_counts = Counter(e["cycle"] for e in false_kick_events)
        summary_lines.append("  --- 按阶段统计 ---")
        for phase, cnt in sorted(phase_counts.items()):
            summary_lines.append(f"    {phase}: {cnt}次")
        summary_lines.append("")
        summary_lines.append("  --- 按循环统计 ---")
        for cyc, cnt in sorted(cycle_counts.items()):
            summary_lines.append(f"    循环#{cyc}: {cnt}次")
        summary_lines.append("")

    if total_false_kicks == 0:
        summary_lines.append("  测试结果: PASS (未检测到误脚踢信号)")
    else:
        summary_lines.append(f"  测试结果: FAIL (共检测到 {total_false_kicks} 次误脚踢信号)")

    summary_lines.append("=" * 60)

    summary_text = "\n".join(summary_lines)
    print(summary_text)
    log_error(summary_text)

    try:
        summary_file = f"{script_name}_summary_{timestamp}.log"
        with open(summary_file, "w", encoding="utf-8") as f:
            f.write(summary_text + "\n")
        log_error(f"[OK] 汇总报告已保存到: {summary_file}")
    except Exception as e:
        log_error(f"[ERROR] 保存汇总报告失败: {e}")

def main():
    print(SCRIPT_DESCRIPTION)
    DevHandles = None
    MasterLDFHandle = None
    ps = ITECH_IT6121B(SERIAL_PORT, BAUDRATE, TIMEOUT)
    ps.set_log_file(LIN_LOG_FILE)
    cycle_count = 0
    test_start_time = time.time()
    test_end_time = test_start_time + TOTAL_TEST_DURATION_MINUTES * 60

    try:
        DevHandles, MasterLDFHandle = init_lin_device()
        if MasterLDFHandle is None:
            log_error("[ERROR] LIN设备初始化失败，程序退出")
            return

        ps.connect()
        ps.set_current(CURRENT_LIMIT)
        log_error(f"[OK] 限流值设置为 {CURRENT_LIMIT}A")
        ps.output_on()
        ps.set_voltage(VOLTAGE)
        time.sleep(2)
        actual_v = ps.read_actual_voltage()
        log_error(f"[OK] 电源已开启，电压设置为 {VOLTAGE}V，实际输出 {actual_v:.3f}V")
        log_error("[OK] 电源已开启，雷达供电 12V")
        log_error(f"[OK] 测试参数: 每轮监控{MONITOR_DURATION}s | 总测试时长{TOTAL_TEST_DURATION_MINUTES}分钟 | 每轮结束后上下电(断电{POWER_OFF_DURATION}s/上电稳定{POWER_ON_SETTLE}s)")

        log_error("[INIT] 发送 KickSnsrDetnEnb_l=1 使能雷达（第1次）")
        if not send_kicksnsr_enable(MasterLDFHandle):
            log_error("[ERROR] 第1次使能雷达失败，程序退出")
            return
        time.sleep(0.5)
        log_error("[INIT] 发送 KickSnsrDetnEnb_l=1 使能雷达（第2次）")
        if not send_kicksnsr_enable(MasterLDFHandle):
            log_error("[ERROR] 第2次使能雷达失败，程序退出")
            return

        while True:
            if time.time() >= test_end_time:
                log_error(f"[OK] 总测试时间达到 {TOTAL_TEST_DURATION_MINUTES} 分钟，测试结束")
                break

            cycle_count += 1
            log_error(f"")
            log_error(f"{'#'*60}")
            log_error(f"  开始第 {cycle_count} 轮测试")
            log_error(f"{'#'*60}")

            log_error(f"[CYCLE-{cycle_count}] 监控{MONITOR_DURATION}s")
            ok = monitor_phase(MasterLDFHandle, "MONITOR", MONITOR_DURATION, cycle_count)
            if ok is False:
                log_error(f"[CYCLE-{cycle_count}][ERROR] 监控期间雷达异常")
                break
            if ok == "FALSE_KICK":
                log_error(f"[CYCLE-{cycle_count}][PRESERVE] 检测到误脚踢，保留现场，终止测试（不执行上下电）")
                break

            log_error(f"[CYCLE-{cycle_count}] 监控完成，累计误脚踢={len(false_kick_events)}次")

            if time.time() >= test_end_time:
                log_error(f"[OK] 总测试时间达到，跳过上下电")
                break

            log_error(f"[CYCLE-{cycle_count}] 执行上下电操作...")
            pc_ok = power_cycle(ps, MasterLDFHandle, cycle_count)
            if not pc_ok:
                log_error(f"[CYCLE-{cycle_count}][ERROR] 上下电后使能雷达失败，测试终止")
                break

    except KeyboardInterrupt:
        log_error("[WARNING] 用户手动终止测试 (Ctrl+C)")
    except Exception as e:
        log_error(f"[ERROR] 程序异常: {str(e)}")
    finally:
        try:
            ps.output_on()
            ps.set_voltage(12.0)
            time.sleep(1)
            actual_v = ps.read_actual_voltage()
            log_error(f"[OK] 测试结束，恢复12V正常供电，实际输出 {actual_v:.3f}V")
            log_error(f"[OK] 测试结束，恢复12V正常供电")
        except Exception as e:
            log_error(f"[ERROR] 恢复12V供电失败: {str(e)}")

        try:
            if ps.is_connected:
                ps.ser.close()
                ps.is_connected = False
                log_error("[OK] 串口已关闭")
        except Exception as e:
            log_error(f"[ERROR] 关闭串口失败: {str(e)}")

        if MasterLDFHandle is not None:
            LDF_Release(c_uint64(MasterLDFHandle))
        if DevHandles is not None:
            USB_CloseDevice(DevHandles[0])

        print_summary(test_start_time, cycle_count)

if __name__ == "__main__":
    main()
