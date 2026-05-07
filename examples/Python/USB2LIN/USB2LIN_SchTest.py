"""
文件说明：USB2XXX LIN相关函数测试程序
更多帮助：www.toomoss.com
"""
from ctypes import *
import platform
from time import sleep
from usb_device import *
from usb2lin_ex import *


if __name__ == '__main__': 
    LINMasterIndex = 0
    DevHandles = (c_uint * 20)()
    # Scan device
    ret = USB_ScanDevice(byref(DevHandles))
    if(ret == 0):
        print("No device connected!")
        exit()
    else:
        print("Have %d device connected!"%ret)
    # Open device
    ret = USB_OpenDevice(DevHandles[0])
    if(bool(ret)):
        print("Open device success!")
    else:
        print("Open device faild!")
        exit()
    # Get device infomation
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

    # 初始化配置主LIN
    ret = LIN_EX_Init(DevHandles[0],LINMasterIndex,19200,LIN_EX_MASTER)
    if ret != LIN_EX_SUCCESS:
        print("Config Master LIN failed!")
        exit()
    else:
        print("Config Master LIN Success!")
    #发送BREAK信号，一般用于唤醒设备
    LINOutMsg = (LIN_EX_MSG*256)()
    LINMsg = LIN_EX_MSG()
    LINMsg.MsgType = LIN_EX_MSG_TYPE_BK #消息类型为同步间隔信号
    LINMsg.Timestamp = 10 #发送同步间隔信号之后延时10ms
    ret = LIN_EX_MasterSync(DevHandles[0],LINMasterIndex,byref(LINMsg),byref(LINOutMsg),1)
    if ret != 1:
        print("Send LIN break failed!")
        exit()
    else:
        print("Send LIN break success!")
    sleep(0.01)
    # 设置调度表发送次数
    ret = LIN_EX_MasterSetSchRunTimes(DevHandles[0],LINMasterIndex,0xFFFFFFFF)
    if ret != LIN_EX_SUCCESS:
        print("Set Sch RunTimes failed!")
        exit()
    else:
        print("Set Sch RunTimes success!")
    # 调度表模式主机写数据
    data_buffer = (c_byte*8)(0x11,0x22,0x33,0x44,0x55,0x66,0x77,0x88)
    LINMsg = (LIN_EX_MSG*10)()
    for j in range(0,10):
        LINMsg[j].MsgType = LIN_EX_MSG_TYPE_MW #消息类型为主机写数据
        LINMsg[j].Timestamp = 0 #发送完毕数据之后延时10ms
        LINMsg[j].PID = j #高2位的校验数据可以设置为0，底层会自动计算
        LINMsg[j].CheckType = LIN_EX_CHECK_EXT #使用增强型校验
        LINMsg[j].DataLen = 8
        for i in range(0,LINMsg[j].DataLen):
            LINMsg[j].Data[i] = data_buffer[i]
    ret = LIN_EX_MasterStartSch(DevHandles[0],LINMasterIndex,byref(LINMsg),10)
    if ret != LIN_EX_SUCCESS:
        print("Master Start Sch failed!")
        exit()
    sleep(0.01)
    # 循环接收LIN总线上的数据并显示出来
    GetDataTime = 10000 #循环10秒钟获取数据
    while GetDataTime > 0:
        LINOutMsg = (LIN_EX_MSG*1024)() #缓冲区尽量大一点，防止缓冲区溢出，程序异常崩溃
        ret = LIN_EX_SlaveGetData(DevHandles[0],LINMasterIndex,LINOutMsg);
        if ret < LIN_EX_SUCCESS:
            print("LIN slave read data error!")
            exit()
        elif ret > 0:
            for i in range(ret):
                print("S2S","[0x%02X] "%LINOutMsg[i].PID,end='')
                for j in range(LINOutMsg[i].DataLen):
                    print("0x%02X "%LINOutMsg[i].Data[j],end='')
                print("")
        sleep(0.05)
        GetDataTime -= 50
    # Close device
    ret = USB_CloseDevice(DevHandles[0])
    if(bool(ret)):
        print("Close device success!")
    else:
        print("Close device faild!")
        exit()
