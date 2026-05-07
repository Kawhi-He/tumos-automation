"""
文件说明：LIN消息记录到文件相关函数
更多帮助：www.toomoss.com
"""
from ctypes import *
import platform
from usb2xxx_ex import *

#文件记录类型
LFT_AUTO       = 0  ///<根据文件后缀名自动识别文件类型
LFT_TEXT       = 1  ///<以txt文件后缀方式记录
LFT_CSV        = 2  ///<表格文件格式
LFT_ASC        = 3  ///<asc文件格式
LFT_BLF        = 4  ///<blf文件格式
LFT_RAW        = 5  ///<原始数据文件格式

#创建文件时指定文件打开方式
FOM_NOT_OPEN  = 0x0000   ///<保留未用
FOM_READ_ONLY = 0x0001   ///<只读模式打开，一般读数据的时候使用该模式
FOM_WRITE_ONLY= 0x0002   ///<写模式打开，一般记录数据到文件的时候使用该模式
FOM_READ_WRITE= 0x0003   ///<写读模式打开，一般用于添加数据到文件的时候使用该模式

#指定文件记录数据时的文件格式，文件格式为LFT_TEXT，LFT_CSV时才有用
TIME_FORMAT_OFFSET   = 0x00   ///<按照"hh:mm.ss.zzz"时间格式记录，时间是设备上电时候开始计时
TIME_FORMAT_INCREMENT= 0x01   ///<按照当前帧跟前一帧的时间差，单位为秒
TIME_FORMAT_SYSTEM   = 0x02   ///<按照"hh:mm.ss.zzz"时间格式记录，时间是当前系统时间
TIME_FORMAT_SEC      = 0x03   ///<按照当前帧跟第一帧的时间差记录时间，单位为秒

def lin_open_file(pFileName,FileType,OpenMode,TimeFormat):
    return USB2XXXEXLib.lin_open_file(pFileName,FileType,OpenMode,TimeFormat)

def lin_save_msg(pHandleFile, pMsg, MsgNum):
    return USB2XXXEXLib.lin_save_msg(pHandleFile, pMsg, MsgNum)

def lin_read_msg(pHandleFile,MsgIndex,pMsg,MsgNum):
    return USB2XXXEXLib.lin_read_msg(pHandleFile,MsgIndex,pMsg,MsgNum)

def lin_get_msg_num(pHandleFile):
    return USB2XXXEXLib.lin_get_msg_num(pHandleFile)

def lin_close_file(pHandleFile):
    return USB2XXXEXLib.lin_close_file(pHandleFile)

