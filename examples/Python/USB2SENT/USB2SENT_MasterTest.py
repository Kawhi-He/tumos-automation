#coding:utf-8
from ctypes import *
import platform
from time import sleep
from usb_device import *
from usb2sent import *


if __name__ == '__main__': 
    libBuildData = (c_char * 32)()
    # 获取库编译日期
    DEV_GetDllBuildTime(byref(libBuildData))
    print("lib build date time: %s"%bytes(libBuildData).decode('ascii'))
    SENT1 = 0
    DevHandles = (c_uint * 20)()
    # 扫描设备并将设备号存放到设备号数组中
    ret = USB_ScanDevice(byref(DevHandles))
    if(ret == 0):
        print("No device connected!")
        exit()
    else:
        print("Have %d device connected!"%ret)
    # 打开设备
    ret = USB_OpenDevice(DevHandles[0])
    if(bool(ret)):
        print("Open device success!")
    else:
        print("Open device faild!")
        exit()
    # 获取设备固件信息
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
    # 初始化SENT
    SENTConfig = SENT_CONFIG()
    SENTConfig.TicksTimeUs = 3
    SENTConfig.MasterMode = SENT_MASTER
    SENTConfig.LowTicks = 5
    SENTConfig.PausePulseTicks = 1
    SENTConfig.NibbleNum = 6
    SENTConfig.IdleLevel = SENT_IDLE_HIGH
    ret = SENT_Init(DevHandles[0],SENT1,byref(SENTConfig))
    if(ret != SENT_SUCCESS):
        print("Config SENT failed!")
        exit()
    else:
        print("Config SENT Success!")
    sleep(0.01)
    # 如果TicksTime不是整数，可以调用该函数重新设置TicksTime
    ret = SENT_SetTickTime(DevHandles[0],SENT1,c_double(3.0))
    if(ret != SENT_SUCCESS):
        print("Set SENT TickTime failed! ret=%d"%ret)
        exit()
    else:
        print("Set SENT TickTime Success!")
    # 循环发送快速通道数据
    SendMsg = (SENT_MSG*5)()
    for i in range(0,len(SendMsg)):
        SendMsg[i].Timestamp = 20 #帧间隔时间，单位为0.1毫秒
        SendMsg[i].TimestampHigh = 1 #当前帧发送次数
        SendMsg[i].MsgType = SENT_MSGTYPE_FAST
        SendMsg[i].Status = 6<<4 #高4位代表数据有效字节数
        for j in range(0,6):
            SendMsg[i].Data[j] = j#填充要发送的数据
    ret = SENT_StartFastMsgTable(DevHandles[0],SENT1,byref(SendMsg),len(SendMsg),0xFFFFFFFF)
    if(ret != SENT_SUCCESS):
        print("Start SENT Table failed! ret=%d"%ret)
        exit()
    else:
        print("Start SENT Table Success!")
    sleep(0.1)
    # 循环读取发送出去的SENT数据
    for t in range(0,10):
        msg = (SENT_MSG*1024)()
        MsgaNum = SENT_GetMsgWithSize(DevHandles[0],SENT1,byref(msg),len(msg))
        for i in range(0,MsgaNum):
            print("[%02d:%02d:%03d][%02X]:"%((msg[i].Timestamp / 600000) % 24, (msg[i].Timestamp / 10000) % 60, (msg[i].Timestamp / 10) % 1000, msg[i].MsgType),end='')
            if ((msg[i].MsgType&0xF) == 1):
                print("STATUS=%02X"%msg[i].Status,end='')
                print(" DATA=",end='')
                for j in range(0,((msg[i].Status >> 4) & 0xF)):
                    print("%02X "%msg[i].Data[j],end='')
                print(" CRC=%02X"%msg[i].crc);
            elif ((msg[i].MsgType & 0xF) == 2):
                prinf("[%d]ID=%02X DATA=%02X CRC=%02X"%(msg[i].MsgType, msg[i].Data[0], msg[i].Data[1], msg[i].crc))
            elif ((msg[i].MsgType & 0xF) == 3):
                print("[%d]ID=%02X DATA=%04X CRC=%02X"%(msg[i].MsgType, msg[i].Data[0], ((msg[i].Data[1]&0xF) << 8) | msg[i].Data[2], msg[i].crc))
            elif ((msg[i].MsgType & 0xF) == 4):
                print("[%d]ID=%02X DATA=%04X CRC=%02X"%(msg[i].MsgType, msg[i].Data[0], (msg[i].Data[1] << 8) |  msg[i].Data[2], msg[i].crc))
        sleep(0.01)
    # 停止发送SENT
    ret = SENT_StopFastMsgTable(DevHandles[0],SENT1)
    # 停止SENT
    ret = SENT_Stop(DevHandles[0],SENT1)
    # 关闭设备
    ret = USB_CloseDevice(DevHandles[0])
    if(bool(ret)):
        print("Close device success!")
    else:
        print("Close device faild!")
        exit()
