"""
文件说明:USB2XXX_EX导入库
更多帮助:www.toomoss.com
使用说明:程序正常运行,需要将sdk/libs目录复制到程序目录下
"""

from ctypes import *
import platform
import os
import shutil

#复制库文件到程序目录下
if(not os.path.exists("libs")):
    if(os.path.exists("../../../sdk/libs")):
        shutil.copytree("../../../sdk/libs", "./libs")
    else:
        print("libs does not exist,You need to manually copy the libs directory to the current directory")
        exit()

#根据系统自动导入对应的库文件，若没能识别到正确的系统，可以修改下面的源码
if(platform.system()=="Windows"):
    if "64bit" in platform.architecture():
        USB2XXXEXLib = windll.LoadLibrary(os.getcwd()+"/libs/windows/x86_64/USB2XXX_EX.dll" )
    else:
        USB2XXXEXLib = windll.LoadLibrary(os.getcwd()+"/libs/windows/x86_32/USB2XXX_EX.dll" )
elif(platform.system()=="Darwin"):
    USB2XXXEXLib = cdll.LoadLibrary(os.getcwd()+"/libs/mac_os/libUSB2XXX_EX.dylib" )
elif(platform.system()=="Linux"):
    if 'armv7' in platform.machine():
        USB2XXXEXLib = cdll.LoadLibrary(os.getcwd()+"/libs/linux/armv7/libUSB2XXX_EX.so" )
    elif 'mips64' in platform.machine():
        USB2XXXEXLib = cdll.LoadLibrary(os.getcwd()+"/libs/linux/mips64/libUSB2XXX_EX.so" )
    elif 'aarch64' in platform.machine():
        USB2XXXEXLib = cdll.LoadLibrary(os.getcwd()+"/libs/linux/aarch64/libUSB2XXX_EX.so" )
    elif 'arm64' in platform.machine():
        USB2XXXEXLib = cdll.LoadLibrary(os.getcwd()+"/libs/linux/arm64/libUSB2XXX_EX.so" )
    else:
        if "64bit" in platform.architecture():
            USB2XXXEXLib = cdll.LoadLibrary(os.getcwd()+"/libs/linux/x86_64/libUSB2XXX_EX.so" )
        else:
            USB2XXXEXLib = cdll.LoadLibrary(os.getcwd()+"/libs/linux/x86/libUSB2XXX_EX.so" )
else:
    print("unsupported system")
    exit()

