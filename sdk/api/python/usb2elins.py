"""
文件说明：USB2XXX ELINS操作相关函数集合
更多帮助：www.toomoss.com
"""
from ctypes import *
import platform
from usb_device import *
# 函数返回错误值宏定义
ELINS_SUCCESS           =  (0)   # 函数执行成功
ELINS_ERR_NOT_SUPPORT   =  (-1)  # 适配器不支持该函数
ELINS_ERR_USB_WRITE_FAIL=  (-2)  # USB写数据失败
ELINS_ERR_USB_READ_FAIL =  (-3)  # USB读数据失败
ELINS_ERR_CMD_FAIL      =  (-4)  # 命令执行失败
ELINS_ERR_PARAMETER     =  (-5)  # 参数错误

# 命令定义
ELINS_CMD_SDW  = 0x02    #Single Device Write
ELINS_CMD_SDR  = 0x03    #Single Device Read
ELINS_CMD_BW   = 0x04    #Broadcast Write
ELINS_CMD_EBW  = 0x05    #Enhance Broadcast Write
ELINS_CMD_ESDW = 0x06    #Enhance Single Device Write
ELINS_CMD_ESDR = 0x07    #Enhance Single Device Read

# 帧状态定义
ELINS_STATUS_NACK  = 0x01    #写无应答(非广播帧)
ELINS_STATUS_RNRES = 0x02    #读数据无应答
ELINS_STATUS_ECRC  = 0x04    #CRC校验错误
ELINS_STATUS_FERR  = 0x08    #帧异常，实际字节数跟规定的不匹配
ELINS_STATUS_DLEN  = 0x10    #实际数据字节数跟帧头字节数不匹配
ELINS_STATUS_ECMD  = 0x20    #CMD的P0或者P1错误


# ELINS帧结构体
class ELINS_MSG(Structure):
    _fields_ = [
        ("DataLen",c_ubyte),          #Data域中有效数据字节数
        ("BreakBits",c_ubyte),        #发送同步间隔宽度，一般为13
        ("Status",c_ubyte),           #当前帧状态指示，比如帧数据异常可以在这里显示
        ("Flags",c_ubyte),            #bit[0..1]表示通道号
        ("SYNC",c_ubyte),             #固定为0x55
        ("TimeStampHigh",c_ubyte),    #时间戳高位
        ("MsgSendTimes",c_ushort),    #当前帧发送次数
        ("TimeStamp",c_uint),        #接收帧时为时间戳低位，单位为10us，发送数据时为帧间隔时间，单位为微秒(us)
        ("CmdCode",c_ubyte),          #命令
        ("DevID",c_ubyte),            #设备ID
        ("RegAddr",c_ushort),         #寄存器地址
        ("Crc16",c_ushort),           #CRC校验数据，发送时不用填，底层会自动计算，读取时为读到的实际校验数据
        ("Data",c_ubyte*64),         #数据存储数组，数组里面的有效数据通过DataLen决定
        ("ACKValue",c_ubyte*4),      #发送需要应答的帧时存储应答数据
        ("_Res",c_ubyte*2)
    ]

# ELINS调度表信息
class ELINS_SCH_INFO(Structure):
    _fields_ = [
        ("SchSendTimes",c_uint), # 调度表发送次数，若为0xFFFFFFFF,表示一直循环发送
        ("SchSendIndex",c_uint), # 当前调度表发送次数
        ("MsgSendIndex",c_uint), # 当前帧发送次数索引
        ("AllMsgLen",c_uint),    # 调度表里面包含帧数
        ("MsgIndex",c_ushort),   # 当前发送帧在调度表里面的索引模式
        ("RunFlag",c_ubyte),     # 调度表运行标志
        ("SaveTxMsg",c_ubyte)
    ]

# 接口函数定义

def ELINS_Init(DevHandle, Index, BaudRate, MasterMode, ResEnable, Ver):
    return USB2XXXLib.ELINS_Init(DevHandle, Index, BaudRate, MasterMode, ResEnable, Ver)
def ELINS_SetRevTime(DevHandle, Index,TimeUs):
    return USB2XXXLib.ELINS_SetRevTime(DevHandle, Index,TimeUs)
def ELINS_MasterStartSch(DevHandle, Index, pMsg, MsgLen, SendTimes, ReadBackFlag):
    return USB2XXXLib.ELINS_MasterStartSch(DevHandle, Index, pMsg, MsgLen, SendTimes, ReadBackFlag)
def ELINS_GetMsg(DevHandle, Index, pMsg, BufferSize):
    return USB2XXXLib.ELINS_GetMsg(DevHandle, Index, pMsg, BufferSize)
def ELINS_MasterStopSch(DevHandle, Index):
    return USB2XXXLib.ELINS_MasterStopSch(DevHandle, Index)
def ELINS_Stop(DevHandle, Index):
    return USB2XXXLib.ELINS_Stop(DevHandle, Index)
def ELINS_GetStartTime(DevHandle, Index):
    return USB2XXXLib.ELINS_GetStartTime(DevHandle, Index)
def ELINS_GetSchInfo(DevHandle, Index, pSchInfo):
    return USB2XXXLib.ELINS_GetSchInfo(DevHandle, Index, pSchInfo)
