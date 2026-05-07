"""
文件说明：USB2XXX PWM相关函数测试程序
更多帮助：www.toomoss.com
"""
from ctypes import *
import platform
from time import sleep
from usb_device import *
from usb2pwm import *

if __name__ == '__main__': 
    DevIndex = 0
    LIN1 = 0
    LIN2 = 1
    DevHandles = (c_int * 20)()
    # Scan device
    ret = USB_ScanDevice(byref(DevHandles))
    if(ret == 0):
        print("No device connected!")
        exit()
    else:
        print("Have %d device connected!"%ret)
    # Open device
    ret = USB_OpenDevice(DevHandles[DevIndex])
    if(bool(ret)):
        print("Open device success!")
    else:
        print("Open device faild!")
        exit()
    # Get device infomation
    USB2XXXInfo = DEVICE_INFO()
    USB2XXXFunctionString = (c_char * 256)()
    ret = DEV_GetDeviceInfo(DevHandles[DevIndex],byref(USB2XXXInfo),byref(USB2XXXFunctionString))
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
    # 初始化PWM
    Frequency = 10000 #频率，单位为Hz
    Polarity = 0 #波形空闲极性，0-低电平，1-高电平
    Precision = 1000 #占空比精度，设置为1000表示占空比调节精度为0.1%
    DutyCycle = 500 #占空比值，实际输出占空比=DutyCycle/Precision
    ret = PWM2_Init(DevHandles[DevIndex],LIN1,Frequency,Polarity,Precision,DutyCycle)
    if ret != PWM_SUCCESS:
        print("Initialize pwm faild!")
        exit()
    else:
        print("Initialize pwm sunccess!")
    DutyCycle = 400 #占空比设置为40%
    ret = PWM2_Init(DevHandles[DevIndex],LIN2,Frequency,Polarity,Precision,DutyCycle)
    if ret != PWM_SUCCESS:
        print("Initialize pwm faild!")
        exit()
    else:
        print("Initialize pwm sunccess!")
    # 启动PWM,RunTimeOfUs之后自动停止，利用该特性可以控制输出脉冲个数，脉冲个数=RunTimeOfUs*1000000/Frequency
    RunTimeOfUs = 0
    ret = PWM2_Start(DevHandles[DevIndex],LIN1,RunTimeOfUs)
    if(ret != PWM_SUCCESS):
        print("Start pwm faild!")
        exit()
    else:
        print("Start pwm sunccess!")
    ret = PWM2_Start(DevHandles[DevIndex],LIN2,RunTimeOfUs)
    if(ret != PWM_SUCCESS):
        print("Start pwm faild!")
        exit()
    else:
        print("Start pwm sunccess!")
    #延时10秒，也就是让PWM输出10秒时间后停止输出
    sleep(100)
    # 停止PWM
    ret = PWM2_Stop(DevHandles[DevIndex],LIN1)
    if(ret != PWM_SUCCESS):
        print("Stop pwm faild!");
        exit()
    else:
        print("Stop pwm sunccess!")
    ret = PWM2_Stop(DevHandles[DevIndex],LIN2)
    if(ret != PWM_SUCCESS):
        print("Stop pwm faild!");
        exit()
    else:
        print("Stop pwm sunccess!")
    # Close device
    ret = USB_CloseDevice(DevHandles[DevIndex])
    if(bool(ret)):
        print("Close device success!")
    else:
        print("Close device faild!")
        exit()
