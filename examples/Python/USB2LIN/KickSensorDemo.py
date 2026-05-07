"""
文件说明：USB2LIN LDF方式发送KickSnsrDetnEnb_l信号示例
更多帮助：www.toomoss.com
"""
from ctypes import *
import platform
from time import sleep
from usb_device import *
from ldf_parser import *
from usb2lin_ex import *

if __name__ == '__main__': 
    LIN1 = 0  # 使用LIN1通道
    DevHandles = (c_uint * 20)()
    
    # 循环配置参数
    # 0表示无限循环，其他数字表示循环持续时间（秒）
    LOOP_DURATION = 20 # 无限循环，用于监控
    
    # 监控配置
    MONITOR_ENABLED = True  # 启用监控功能
    LOG_FILE = "lin_monitor.log"  # 日志文件路径
    
    # 位监控配置
    MONITOR_BIT_ENABLED = True  # 启用位监控功能
    TARGET_FRAME_IDS = [14, 16, 19, 20, 21, 22, 23]  # 要监控的帧ID（包括实际捕获到的帧）
    TARGET_BYTE_INDEX = 0  # 要监控的字节索引（从0开始）
    TARGET_BIT_INDEX = 6  # 要监控的位索引（从0开始，0是最低位）
    
    # 扫描设备
    print("Scanning for USB2XXX devices...")
    ret = USB_ScanDevice(byref(DevHandles))
    if(ret == 0):
        print("No device connected!")
        print("Please check:")
        print("1. Device is properly connected")
        print("2. USB drivers are installed")
        print("3. Run the script as administrator")
        print("4. Make sure no other application is using the device")
        exit()
    else:
        print("Have %d device connected!"%ret)
        for i in range(0, ret):
            print("Device %d Handle: %d"%(i, DevHandles[i]))
    
    # 打开设备
    ret = USB_OpenDevice(DevHandles[0])
    if(bool(ret)):
        print("Open device success!")
    else:
        print("Open device faild!")
        exit()
    
    # 获取设备信息
    USB2XXXInfo = DEVICE_INFO()
    USB2XXXFunctionString = (c_char * 256)()
    ret = DEV_GetDeviceInfo(DevHandles[0],byref(USB2XXXInfo),byref(USB2XXXFunctionString))
    if(bool(ret)):
        print("USB2XXX device infomation:")
        print("--Firmware Name: %s"%bytes(USB2XXXInfo.FirmwareName).decode('ascii'))
        print("--Firmware Version: v%d.%d.%d"%((USB2XXXInfo.FirmwareVersion>>24)&0xFF,(USB2XXXInfo.FirmwareVersion>>16)&0xFF,USB2XXXInfo.FirmwareVersion&0xFFFF))
        print("--Hardware Version: v%d.%d.%d"%((USB2XXXInfo.HardwareVersion>>24)&0xFF,(USB2XXXInfo.HardwareVersion>>16)&0xFF,USB2XXXInfo.HardwareVersion&0xFFFF))
        print("--Build Date: %s"%bytes(USB2XXXInfo.BuildDate).decode('ascii'))
        print("--Serial Number: ",end='')
        for i in range(0, len(USB2XXXInfo.SerialNumber)):
            print("%08X"%USB2XXXInfo.SerialNumber[i],end='')
        print("")
        print("--Function String: %s"%bytes(USB2XXXFunctionString.value).decode('ascii'))
    else:
        print("Get device infomation faild!")
        exit()
    
    # 解析LDF文件并初始化LIN1通道为主机
    ldf_file_path = b"F:\\Quectel\\tools\\20250627-jh1-B_SUV-LHZCU_LIN8_V3.1.ldf"
    MasterLDFHandle = LDF_ParserFile(DevHandles[0], LIN1, LIN_EX_MASTER, ldf_file_path)
    if(MasterLDFHandle == 0):
        print("解析LDF文件失败")
        exit()
    print("ProtocolVersion = %d"%LDF_GetProtocolVersion(c_uint64(MasterLDFHandle)))
    print("LINSpeed = %d"%LDF_GetLINSpeed(c_uint64(MasterLDFHandle)))
    
    # 打印LDF文件包含的帧信息
    MasterName = (c_char * 64)()
    LDF_GetMasterName(c_uint64(MasterLDFHandle), MasterName)
    print("Master Name = %s"%bytes(MasterName.value).decode('ascii'))
    
    FrameLen = LDF_GetFrameQuantity(c_uint64(MasterLDFHandle))
    for i in range(0, FrameLen):
        FrameName = (c_char * 64)()
        if (LDF_PARSER_OK == LDF_GetFrameName(c_uint64(MasterLDFHandle), i, FrameName)):
            PublisherName = (c_char * 64)()
            LDF_GetFramePublisher(c_uint64(MasterLDFHandle), FrameName, PublisherName)
            if (bytes(MasterName.value).decode('ascii') == bytes(PublisherName.value).decode('ascii')):
                # 当前帧为主机发送数据帧
                print("[MW]Frame[%d].Name=%s  Publisher=%s"%(i, bytes(FrameName.value).decode('ascii'), bytes(PublisherName.value).decode('ascii')))
            else:
                # 当前帧为主机读数据帧
                print("[MR]Frame[%d].Name=%s  Publisher=%s"%(i, bytes(FrameName.value).decode('ascii'), bytes(PublisherName.value).decode('ascii')))
            
            SignalNum = LDF_GetFrameSignalQuantity(c_uint64(MasterLDFHandle), FrameName)
            for j in range(0, SignalNum):
                SignalName = (c_char * 64)()
                if (LDF_PARSER_OK == LDF_GetFrameSignalName(c_uint64(MasterLDFHandle), FrameName, j, SignalName)):
                    print("----Signal[%d].Name=%s"%(j, bytes(SignalName.value).decode('ascii')))
    
    # 设置KickSnsrDetnEnb_l信号值为1（启用）
    print("\nSetting KickSnsrDetnEnb_l = 1")
    ret = LDF_SetSignalValue(c_uint64(MasterLDFHandle), b"LHZCU_LHZCULIN8_FrP00", b"KickSnsrDetnEnb_l", c_double(1))
    if ret == LDF_PARSER_OK:
        print("Set KickSnsrDetnEnb_l = 1 success")
    else:
        print("Set KickSnsrDetnEnb_l = 1 failed, error code: %d"%ret)
    
    # 从PID中提取实际的ID值（去掉校验位）
    def get_lin_id(pid):
        # LIN PID格式：D0-D5是ID，D6-D7是校验位
        return pid & 0x3F
    
    # 位监控函数
    def monitor_bit_change():
        import time
        current_time = time.strftime("%Y-%m-%d %H:%M:%S")
        
        # 使用LDF_GetRawMsg获取原始LIN报文
        from usb2lin_ex import LIN_EX_MSG
        lin_msg = LIN_EX_MSG()
        
        # 连续读取多个报文，确保不会错过目标帧
        for i in range(10):
            ret = LDF_GetRawMsg(c_uint64(MasterLDFHandle), byref(lin_msg), 1)
            
            if ret > 0:
                # 提取实际的ID值
                actual_id = get_lin_id(lin_msg.PID)
                # 打印所有接收到的帧数据
                print(f"[{current_time}] LIN Frame: PID={lin_msg.PID}, Actual ID={actual_id}, DataLen={lin_msg.DataLen}, MsgType={lin_msg.MsgType}")
                
                # 检查数据长度是否足够
                if lin_msg.DataLen > TARGET_BYTE_INDEX:
                    # 打印完整的数据
                    data_str = "Data: "
                    for i in range(lin_msg.DataLen):
                        data_str += f"0x{lin_msg.Data[i]:02X} "
                    print(data_str)
                    
                    # 获取目标字节
                    target_byte = lin_msg.Data[TARGET_BYTE_INDEX]
                    # 检查目标位
                    target_bit = (target_byte >> TARGET_BIT_INDEX) & 1
                    
                    print(f"[{current_time}] Bit monitor: Frame ID={actual_id}, Byte={TARGET_BYTE_INDEX}, Bit={TARGET_BIT_INDEX}, Value={target_bit}")
                    
                    # 记录位变化
                    if MONITOR_ENABLED:
                        log_message = f"[{current_time}] BIT CHANGE: Frame ID={actual_id}, Byte={TARGET_BYTE_INDEX}, Bit={TARGET_BIT_INDEX}, Value={target_bit}\n"
                        with open(LOG_FILE, "a") as f:
                            f.write(log_message)
                else:
                    print(f"[{current_time}] Frame ID {actual_id} has insufficient data length for bit monitoring")
            else:
                print(f"[{current_time}] No LIN message received, error code: {ret}")
            
            # 短暂延时
            sleep(0.01)
        
    # 监控函数
    def monitor_lin_messages():
        import time
        current_time = time.strftime("%Y-%m-%d %H:%M:%S")
        
        # 检测绿色报文（ID: 14, 16 - 主机读）
        print("\nMonitoring LIN messages...")
        
        # 检测蓝色报文（ID: 13, 17 - 主机写）
        # 执行调度表
        ret = LDF_ExeSchToBus(c_uint64(MasterLDFHandle), b"FM_Normal_LHZCU_LIN8", 1)
        
        if ret == LDF_PARSER_OK:
            # 读取从机返回的数据
            ret_kick = LDF_ExeFrameToBus(c_uint64(MasterLDFHandle), b"KickSnsr_LHZCULIN8_FrP01", 1)
            
            if ret_kick == LDF_PARSER_OK:
                # 读取KickSnsr_LHZCULIN8_FrP01帧的信号值
                ValueStr = (c_char * 64)()
                LDF_GetSignalValueStr(c_uint64(MasterLDFHandle), b"KickSnsr_LHZCULIN8_FrP01", b"KickSnsrSts_l", ValueStr)
                kick_sts = bytes(ValueStr.value).decode('ascii')
                
                LDF_GetSignalValueStr(c_uint64(MasterLDFHandle), b"KickSnsr_LHZCULIN8_FrP01", b"KickSnsrKickDetnSts_l", ValueStr)
                kick_detect = bytes(ValueStr.value).decode('ascii')
                
                LDF_GetSignalValueStr(c_uint64(MasterLDFHandle), b"KickSnsr_LHZCULIN8_FrP01", b"KickSnsrDfct_l", ValueStr)
                kick_fault = bytes(ValueStr.value).decode('ascii')
                
                print(f"[{current_time}] Green messages (KickSnsr): STS={kick_sts}, DETECT={kick_detect}, FAULT={kick_fault}")
                
                # 检查是否正常
                if "Fault" in kick_fault or "Not_Active" in kick_sts:
                    log_message = f"[{current_time}] WARNING: KickSnsr not normal - STS={kick_sts}, FAULT={kick_fault}\n"
                    print(log_message.strip())
                    if MONITOR_ENABLED:
                        with open(LOG_FILE, "a") as f:
                            f.write(log_message)
                
                # 执行位监控
                if MONITOR_BIT_ENABLED:
                    monitor_bit_change()
            else:
                # 绿色报文不正常
                log_message = f"[{current_time}] ERROR: Failed to read KickSnsr messages (green) - Error code: {ret_kick}\n"
                print(log_message.strip())
                if MONITOR_ENABLED:
                    with open(LOG_FILE, "a") as f:
                        f.write(log_message)
        else:
            # 蓝色报文不正常
            log_message = f"[{current_time}] ERROR: Failed to execute schedule table (blue messages) - Error code: {ret}\n"
            print(log_message.strip())
            if MONITOR_ENABLED:
                with open(LOG_FILE, "a") as f:
                    f.write(log_message)
    
    # 执行正常调度表（循环执行）
    print("\nExecuting FM_Normal_LHZCU_LIN8 schedule table in loop...")
    if LOOP_DURATION == 0:
        print("Loop duration: Infinite (press Ctrl+C to stop)")
    else:
        print("Loop duration: %d seconds"%LOOP_DURATION)
    
    print("Monitoring green and blue LIN messages...")
    print(f"Log file: {LOG_FILE}")
    
    import time
    start_time = time.time()
    
    # 初始化日志文件
    if MONITOR_ENABLED:
        with open(LOG_FILE, "w") as f:
            f.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] LIN message monitoring started\n")
    
    try:
        while True:
            # 检查是否达到了指定的循环时间
            if LOOP_DURATION > 0 and (time.time() - start_time) >= LOOP_DURATION:
                print("\nLoop duration reached, stopping...")
                break
            
            # 执行监控
            monitor_lin_messages()
            
            # 延时100ms，模拟循环执行间隔
            sleep(0.1)
            
    except KeyboardInterrupt:
        print("\nStopping loop...")
        if MONITOR_ENABLED:
            with open(LOG_FILE, "a") as f:
                f.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Monitoring stopped by user\n")
    
    # 释放LDF解析器
    LDF_Release(c_uint64(MasterLDFHandle))
    
    # 关闭设备
    USB_CloseDevice(DevHandles[0])
    print("\nDemo completed!")
    exit()