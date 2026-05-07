Imports System.Runtime.InteropServices
'注意：使用这些函数需要1.5.30及以上的固件才支持
Module usb2sent
    'SENT初始化结构体
    Public Structure SENT_CONFIG
        Dim TicksTimeUs As Byte    'Ticks时间，单位为us，一般为3
        Dim MasterMode As Byte     '0-从机模式，用于监控SENT总线数据，1-主机模式，用于发送SENT总线数据，bit[7]-使能SPC模式，bit[6]-使能SPC从机响应数据模式
        Dim LowTicks As Byte       '低电平输出Ticks数，低电平输出时间=TicksTimeUs*LowTicks，推荐设置为5
        Dim PausePulseTicks As Byte'暂停脉冲数，0-不输出，1~64对应12Ticks~768Ticks,0xFF-自动长度，但是最小为12Ticks
        Dim NibbleNum As Byte      '快速通道半字节数，不包含CRC，从机模式若是0则自动匹配，主机模式Status高4位代表要发送的有效半字节数
        Dim IdleLevel As Byte      '总线空闲状态，0-空闲低电平，1-空闲高电平
        Dim DataFormat As Byte     '数据格式
        Dim SensorType As Byte     '传感器类型
        Dim CheckType As Byte      '数据校验类型
        Dim CheckWithStatus As Byte'校验是否包含状态位，0-不包含，1-包含
    End Structure
    'SENT帧结构体
    Public Structure SENT_MSG
        Dim Timestamp As UInt32    '接收到信息帧时的时间标识，从SENT控制器初始化开始计时,单位为100us。发送数据时为帧间隔时间，单位为ms
        Dim TimestampHigh As Byte  '时间戳高位
        Dim MsgType As Byte'bit[2..0]:
        '0-错误帧，比如CRC错误，数据不完整等
        '1-快速通道数据
        '2-慢速通道，简短型串行信息,8位数据+4位ID
        '3-慢速通道，增强型串行信息,12位数据+8位ID
        '4-慢速通道，增强型串行信息,16位数据+4位ID
        'bit[3]:1-SPC帧标志,0-普通SENT帧
        'bit[6..4]:通道号标志
        'bit[7]:TXD标志
        Dim Status As Byte         '低4位代表Status，高4位代表DLC
        <MarshalAs(UnmanagedType.ByValArray, SizeConst:=8)> _
        Dim Data As Byte()        '若MsgType为1，里面为半字节数据；若MsgType为2，Data[0]为ID,Data[1]为数据；若MsgType为3或4，Data[0]为ID，Data[1]为高4位或者高8位数据，Data[2]为低8位数据
        Dim crc As Byte           'MsgType若为3或者4，则是6bit有效CRC，其他的为4bit有效CRC，发送数据时最高位为1表示为自定义crc数据，底层不自动计算crc
        Dim Tmtr As UInt16        'Total trigger time，单位为0.01tick
        Dim Tmlow As UInt16       '触发字段,SPC模式时用到,Master low time，单位为0.01tick
    End Structure
    'SENT帧数据格式定义
    Enum SENT_DATA_FORMATS
        H0 = 0
        H1 = 1'CH1=(byte[0]<<8)|(byte[1]<<4)|byte[2],CH2=(byte[5]<<8)|(byte[4]<<4)|byte[3]
        H2 = 2'CH1=(byte[0]<<8)|(byte[1]<<4)|byte[2]
        H3 = 3'CH1=(byte[0]<<9)|(byte[1]<<6)|(byte[2]<<3)|byte[3]
        H4 = 4'CH1=(byte[0]<<8)|(byte[1]<<4)|byte[2],CH2(Counter)=(byte[3]<<4)|byte[4]
        H5 = 5'CH1=(byte[0]<<8)|(byte[1]<<4)|byte[2],CH2=0
        H6 = 6'CH1=(byte[0]<<10)|(byte[1]<<6)|(byte[2]<<2)|(byte[3]>>2),CH2=(byte[5]<<6)|(byte[4]<<2)|(byte[3]&0x03)
        H7 = 7'CH1=(byte[0]<<12)|(byte[1]<<8)|(byte[2]<<4)|byte[3],CH2==(byte[5]<<4)|byte[4]
        'F.6.1 Data Frames with One Multiplexed Fast Channel and 12-bit Sensor Data
        F1_1 = 8'FC=byte[0],CH1=(byte[1]<<8)|(byte[2]<<4)|byte[3]
        F1_2 = 9'FC=byte[0],CH1=(byte[1]<<8)|(byte[2]<<4)|byte[3]
        F1_3 = 10'FC=byte[0],CH1=(byte[1]<<8)|(byte[2]<<4)|byte[3]
        F1_4 = 11'FC=byte[0],DCC=byte[1],CH1=(byte[2]<<8)|(byte[3]<<4)|byte[4]
        F1_5 = 12'FC=byte[0],DCC=byte[1],CH1=(byte[2]<<8)|(byte[3]<<4)|byte[4]
        F1_6 = 13'FC=byte[0],DCC=byte[1],CH1=(byte[2]<<8)|(byte[3]<<4)|byte[4]
        'F.6.2 Data Frames with One Multiplexed Fast Channel and 16-bit Sensor Data
        F2_1 = 14'FC=byte[0],CH1=(byte[1]<<12)|(byte[2]<<8)|(byte[3]<<4)|byte[4]
        F2_2 = 15'FC=byte[0],CH1=(byte[1]<<12)|(byte[2]<<8)|(byte[3]<<4)|byte[4]
        F2_3 = 16'FC=byte[0],CH1=(byte[1]<<12)|(byte[2]<<8)|(byte[3]<<4)|byte[4]
        F2_4 = 17'FC=byte[0],DCC=byte[1],CH1=(byte[2]<<12)|(byte[3]<<8)|(byte[4]<<4)|byte[5]
        'F.6.3 Data Frames with Two Multiplexed Fast Channels with Sensor Data
        F3_1 = 18'FC=byte[0],CH1=(byte[1]<<8)|(byte[2]<<4)|byte[3],CH2=(byte[5]<<4)|byte[4]
        F3_2 = 19'FC=byte[0],CH1=(byte[1]<<6)|(byte[2]<<2)|(byte[3]>>2),CH2=(byte[5]<<6)|(byte[4]<<2)|(byte[3]&0x03)
        F3_3 = 20'FC=byte[0],CH1=(byte[1]<<12)|(byte[2]<<8)|(byte[3]<<4)|byte[4],CH2=(byte[7]<<8)|(byte[6]<<4)|byte[5]
        F3_4 = 21'FC=byte[0],CH1=(byte[1]<<10)|(byte[2]<<6)|(byte[3]<<2)|(byte[4]>>2),CH2=(byte[7]<<10)|(byte[6]<<6)|(byte[5]<<2)|(byte[4]&0x03)
        F3_5 = 22'FC=byte[0],DCC=byte[1],CH1=(byte[2]<<8)|(byte[3]<<4)|byte[4],CH2=(byte[7]<<8)|(byte[6]<<4)|byte[5]
        'F.6.4 Data Frames with Free to Use Data
        F4_1 = 23'FC=byte[0]
        F4_2 = 24'FC=byte[0]
        F4_3 = 25'FC=byte[0]
        F4_4 = 26'FC=byte[0]
        F4_5 = 27'FC=byte[0]
        F4_6 = 28'FC=byte[0],DCC=byte[1]
        F4_7 = 29'FC=byte[0],DCC=byte[1]
        F4_8 = 30'FC=byte[0],DCC=byte[1]
        F4_9 = 31'FC=byte[0],DCC=byte[1]
    End Enum

    '函数调用出错后返回值定义
    Public Const  SENT_SUCCESS             As Int32 =  (0)   '函数执行成功
    Public Const  SENT_ERR_NOT_SUPPORT     As Int32 =  (-1)  '适配器不支持该函数
    Public Const  SENT_ERR_USB_WRITE_FAIL  As Int32 =  (-2)  'USB写数据失败
    Public Const  SENT_ERR_USB_READ_FAIL   As Int32 =  (-3)  'USB读数据失败
    Public Const  SENT_ERR_CMD_FAIL        As Int32 =  (-4)  '命令执行失败
    Public Const  SENT_ERR_PARAMETER       As Int32 =  (-5)  '函数参数传入有误
    Public Const  SENT_ERR_MSG_TYPE        As Int32 =  (-6)  '当前函数不支持该消息类型

    'SENT主从模式宏定义
    Public Const  SENT_MASTER         As Byte =  &H01   '主机模式，用于模拟主节点发送数据
    Public Const  SENT_SLAVE          As Byte =  &H00   '从机模式，用于监控SENT主机发送出来的数据
    Public Const  SENT_SPC            As Byte =  &H80'使能SPC模式
    Public Const  SENT_SPC_SLAVE_TX   As Byte =  &H40'使能SPC从机模式发送数据


     'SENT消息类型定义，该值在MsgType里面体现
    Public Const  SENT_MSGTYPE_ERROR         As Byte =  0       '错误帧，比如CRC错误，数据不完整等
    Public Const  SENT_MSGTYPE_FAST          As Byte =  1       '快速通道数据,数据存放在Data[0]~Data[7]里面，Status的高4位代表数据有效半字节数
    Public Const  SENT_MSGTYPE_SLOW_SHORT    As Byte =  2       '慢速通道，简短型串行信息,8位数据+4位ID,Data[0]为ID,Data[1]为数据
    Public Const  SENT_MSGTYPE_SLOW_ENH1     As Byte =  3       '慢速通道，增强型串行信息,12位数据+8位ID,Data[0]为ID，Data[1]为高4位数据,Data[2]为低8位数据
    Public Const  SENT_MSGTYPE_SLOW_ENH2     As Byte =  4       '慢速通道，增强型串行信息,16位数据+4位ID,Data[0]为ID，Data[1]为高8位数据,Data[2]为低8位数据
    Public Const  SENT_MSGTYPE_TX            As Byte =  &H80    '当前帧为发送数据帧
    Public Const  SENT_MSGTYPE_SPC           As Byte =  &H08    '当前帧为SPC模式帧

    'SENT总线空闲电平
    Public Const  SENT_IDLE_HIGH    As Byte =  1 '总线空闲时为高电平，数据输出低电平脉冲
    Public Const  SENT_IDLE_LOW     As Byte =  0 '总线空闲时为低电平，数据输出高电平脉冲
    
    '函数定义
    Declare Function SENT_Init Lib "USB2XXX.dll" (ByVal DevHandle As UInt32,ByVal Channel As Byte, ByRef pConfig As SENT_CONFIG) As Int32
    Declare Function SENT_SetTickTime Lib "USB2XXX.dll" (ByVal DevHandle As UInt32, ByVal Channel As Byte, ByVal TickTimeUs As double ) As Int32
    Declare Function SENT_SendMsg Lib "USB2XXX.dll" (ByVal DevHandle As UInt32, ByVal Channel As Byte, <[In]()> ByVal pSentMsg As SENT_MSG() , ByVal MsgNum As UInt32) As Int32
    Declare Function SENT_StartFastMsgTable Lib "USB2XXX.dll" (ByVal DevHandle As UInt32, ByVal Channel As Byte, <[In]()> ByVal pSentMsg As SENT_MSG(), ByVal MsgNum As UInt32, ByVal SendTimes As UInt32) As Int32
    Declare Function SENT_UpdateFastMsgTable Lib "USB2XXX.dll" (ByVal DevHandle As UInt32, ByVal Channel As Byte, ByVal StartMsgIndex As Byte, <[In]()> ByVal pSentMsg As SENT_MSG(), ByVal MsgNum As UInt32) As Int32
    Declare Function SENT_StopFastMsgTable Lib "USB2XXX.dll" (ByVal DevHandle As UInt32, ByVal Channel As Byte) As Int32
    Declare Function SENT_StartSPCMsgTable Lib "USB2XXX.dll" (ByVal DevHandle As UInt32, ByVal Channel As Byte, <[In]()> ByVal pSentMsg As SENT_MSG(), ByVal MsgNum As UInt32, ByVal SendTimes As UInt32) As Int32
    Declare Function SENT_UpdateSPCMsgTable Lib "USB2XXX.dll" (ByVal DevHandle As UInt32, ByVal Channel As Byte, ByVal StartMsgIndex As Byte, <[In]()> ByVal pSentMsg As SENT_MSG(), ByVal MsgNum As UInt32) As Int32
    Declare Function SENT_StopSPCMsgTable Lib "USB2XXX.dll" (ByVal DevHandle As UInt32, ByVal Channel As Byte) As Int32
    Declare Function SENT_StartSlowMsgTable Lib "USB2XXX.dll" (ByVal DevHandle As UInt32, ByVal Channel As Byte, <[In]()> ByVal pSentMsg As SENT_MSG(), ByVal MsgNum As UInt32, ByVal SendTimes As UInt32) As Int32
    Declare Function SENT_UpdateSlowMsgTable Lib "USB2XXX.dll" (ByVal DevHandle As UInt32, ByVal Channel As Byte, ByVal StartMsgIndex As Byte, <[In]()> ByVal pSentMsg As SENT_MSG(), ByVal MsgNum As UInt32) As Int32
    Declare Function SENT_StopSlowMsgTable Lib "USB2XXX.dll" (ByVal DevHandle As UInt32, ByVal Channel As Byte) As Int32
    Declare Function SENT_GetMsg Lib "USB2XXX.dll" (ByVal DevHandle As UInt32, ByVal Channel As Byte, <[Out]()> ByVal pSentMsg As SENT_MSG()) As Int32
    Declare Function SENT_GetMsgWithSize Lib "USB2XXX.dll" (ByVal DevHandle As UInt32, ByVal Channel As Byte, <[Out]()> ByVal pSentMsg As SENT_MSG(), ByVal BufSize As UInt32) As Int32
    Declare Function SENT_GetStartTime Lib "USB2XXX.dll" (ByVal DevHandle As UInt32, ByVal Channel As Byte) As UInt64
    Declare Function SENT_ResetStartTime Lib "USB2XXX.dll" (ByVal DevHandle As UInt32, ByVal Channel As Byte) As Int32
    Declare Function SENT_Stop Lib "USB2XXX.dll" (ByVal DevHandle As UInt32, ByVal Channel As Byte) As Int32
    Declare Function SENT_MsgDecode Lib "USB2XXX.dll" (ByVal DataFormat As SENT_DATA_FORMATS, <[In]()> ByVal pSentMsg As SENT_MSG(), ByVal MsgNum As UInt32, <Out()> ByVal pDataCh1 As UInt32(), <Out()> ByVal pDataCh2 As UInt32()) As Int32
    Declare Function SENT_MsgDecodeEx Lib "USB2XXX.dll" (ByVal DataFormat As SENT_DATA_FORMATS, <[In]()> ByVal pSentMsg As SENT_MSG(), ByVal MsgNum As UInt32, <Out()> ByVal pDataCh1 As UInt32(), <Out()> ByVal pDataCh2 As UInt32(), <Out()> ByVal pFC As Byte(), <Out()> ByVal pDCC As Byte()) As Int32

End Module
