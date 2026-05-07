"""
文件说明：USB2XXX LIN相关函数测试程序
更多帮助：www.toomoss.com
硬件连接：测试前将LIN1接到LIN2
"""
from ctypes import *
import platform
from time import sleep
from usb_device import *
from usb2lin_ex import *


if __name__ == '__main__': 
    LINSlaveIndex = 0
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
    # 初始化配置从LIN
    ret = LIN_EX_Init(DevHandles[0],LINSlaveIndex,19200,LIN_EX_SLAVE)
    if ret != LIN_EX_SUCCESS:
        print("Config Slave LIN failed!")
        exit()
    else:
        print("Config Slave LIN Success!")
    d=1
    # 从机读数据
    LINOutMsg = (LIN_EX_MSG*1024)() #缓冲区尽量大一点，防止缓冲区溢出，程序异常崩溃
    for t in range(0,1000000):
        #sleep(0.1)
        ret = LIN_EX_SlaveGetData(DevHandles[0],LINSlaveIndex,LINOutMsg);
        if ret < LIN_EX_SUCCESS:
            print("LIN slave read data error!ret=%d"%ret)
            exit()
        elif ret > 0:
            if(((LINOutMsg[0].PID&0x3F)==0x3C)and(LINOutMsg[0].Data[0]==2)):
                data_buf=(c_byte*16)(0x01,0x02,0x03,0x04,0x05,0x06,0x07,0x08,0x09,0x0A,0x0b,0x0c,0x0d,0x0e,0x0f,0x10)
                LIN_EX_SetSlaveRespData(DevHandles[0],LINSlaveIndex,0x3D,data_buf,16,0,1)
            elif(((LINOutMsg[0].PID&0x3F)==0x3C)and(LINOutMsg[0].Data[0]==1)):
                data_buf = (c_byte*8)(0x11,0x22,0x33,0x44,0x55,0x66,0x77,0x88)
                LIN_EX_SetSlaveRespData(DevHandles[0],LINSlaveIndex,0x3D,data_buf,8,0,1)
            for i in range(ret):
                print("S2S","[0x%02X] "%LINOutMsg[i].PID,end='')
                for j in range(LINOutMsg[i].DataLen):
                    print("0x%02X "%LINOutMsg[i].Data[j],end='')
                print("")
