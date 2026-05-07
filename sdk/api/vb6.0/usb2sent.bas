Attribute VB_Name = "usb2sent"
Public Const SENT_SUCCESS            As Byte =  (0)   '函数执行成功
Public Const SENT_ERR_NOT_SUPPORT    As Byte =  (-1)  '适配器不支持该函数
Public Const SENT_ERR_USB_WRITE_FAIL As Byte =  (-2)  'USB写数据失败
Public Const SENT_ERR_USB_READ_FAIL  As Byte =  (-3)  'USB读数据失败
Public Const SENT_ERR_CMD_FAIL       As Byte =  (-4)  '命令执行失败
Public Const SENT_ERR_PARAMETER      As Byte =  (-5)  '函数参数传入有误
Public Const SENT_ERR_MSG_TYPE       As Byte =  (-6)  '当前函数不支持该消息类型

Public Const SENT_MASTER        = 1   '主机模式，用于模拟主节点发送数据
Public Const SENT_SLAVE         = 0   '从机模式，用于监控SENT主机发送出来的数据
Public Const SENT_SPC           = &H80'使能SPC模式
Public Const SENT_SPC_SLAVE_TX  = &H40'使能SPC从机模式发送数据

Public Const SENT_MSGTYPE_ERROR         = 0       '错误帧，比如CRC错误，数据不完整等
Public Const SENT_MSGTYPE_FAST          = 1       '快速通道数据,数据存放在Data[0]~Data[7]里面，Status的高4位代表数据有效半字节数
Public Const SENT_MSGTYPE_SLOW_SHORT    = 2       '慢速通道，简短型串行信息,8位数据+4位ID,Data[0]为ID,Data[1]为数据
Public Const SENT_MSGTYPE_SLOW_ENH1     = 3       '慢速通道，增强型串行信息,12位数据+8位ID,Data[0]为ID，Data[1]为高4位数据,Data[2]为低8位数据
Public Const SENT_MSGTYPE_SLOW_ENH2     = 4       '慢速通道，增强型串行信息,16位数据+4位ID,Data[0]为ID，Data[1]为高8位数据,Data[2]为低8位数据
Public Const SENT_MSGTYPE_TX            = &H80    '当前帧为发送数据帧
Public Const SENT_MSGTYPE_SPC           = &H08    '当前帧为SPC模式帧

Public Const SENT_IDLE_HIGH    = 1 '总线空闲时为高电平，数据输出低电平脉冲
Public Const SENT_IDLE_LOW     = 0 '总线空闲时为低电平，数据输出高电平脉冲


Public Type SENT_CONFIG
    TicksTimeUs As Byte      'Ticks时间，单位为us，一般为3
    MasterMode As Byte       '0-从机模式，用于监控SENT总线数据，1-主机模式，用于发送SENT总线数据，bit[7]-使能SPC模式，bit[6]-使能SPC从机响应数据模式
    LowTicks As Byte         '低电平输出Ticks数，低电平输出时间=TicksTimeUs*LowTicks，推荐设置为5
    PausePulseTicks As Byte  '暂停脉冲数，0-不输出，1~64对应12Ticks~768Ticks,0xFF-自动长度，但是最小为12Ticks
    NibbleNum As Byte        '快速通道半字节数，不包含CRC，从机模式若是0则自动匹配，主机模式Status高4位代表要发送的有效半字节数
    IdleLevel As Byte        '总线空闲状态，0-空闲低电平，1-空闲高电平
    DataFormat As Byte       '数据格式
    SensorType  As Byte      '传感器类型
    CheckType As Byte        '数据校验类型
    CheckWithStatus  As Byte '校验是否包含状态位
End Type

Public Type SENT_MSG
    Timestamp As Long      '接收到信息帧时的时间标识，从SENT控制器初始化开始计时,单位为100us。发送数据时为帧间隔时间，单位为ms
    TimestampHigh As Byte  '时间戳高位
    MsgType As Byte'bit[2..0]:
    '0-错误帧，比如CRC错误，数据不完整等
    '1-快速通道数据
    '2-慢速通道，简短型串行信息,8位数据+4位ID
    '3-慢速通道，增强型串行信息,12位数据+8位ID
    '4-慢速通道，增强型串行信息,16位数据+4位ID
    'bit[3]:1-SPC帧标志,0-普通SENT帧
    'bit[6..4]:通道号标志
    'bit[7]:TXD标志
    Status As Byte         '低4位代表Status，高4位代表DLC
    Data(7) As Byte        '若MsgType为1，里面为半字节数据；若MsgType为2，Data[0]为ID,Data[1]为数据；若MsgType为3或4，Data[0]为ID，Data[1]为高4位或者高8位数据，Data[2]为低8位数据
    crc As Byte            'MsgType若为3或者4，则是6bit有效CRC，其他的为4bit有效CRC
    Tmtr As Integer        'Total trigger time，单位为0.01tick
    Tmlow As Integer       '触发字段,SPC模式时用到,Master low time，单位为0.01tick
End Type

Declare Function SENT_Init Lib "USB2XXX.dll" (ByVal DevHandle As Long,ByVal Channel As Byte, ByVal pConfig As Long) As Long
Declare Function SENT_SetTickTime Lib "USB2XXX.dll" (ByVal DevHandle As Long,ByVal Channel As Byte, ByVal TickTimeUs As Double) As Long
Declare Function SENT_SendMsg Lib "USB2XXX.dll" (ByVal DevHandle As Long,ByVal Channel As Byte, ByVal pSentMsg As Long, ByVal MsgNum As Long) As Long
Declare Function SENT_StartFastMsgTable Lib "USB2XXX.dll" (ByVal DevHandle As Long,ByVal Channel As Byte, ByVal pSentMsg As Long, ByVal MsgNum As Long, ByVal SendTimes As Long) As Long
Declare Function SENT_UpdateFastMsgTable Lib "USB2XXX.dll" (ByVal DevHandle As Long,ByVal Channel As Byte, ByVal StartMsgIndex As Byte,ByVal pSentMsg As Long, ByVal MsgNum As Long) As Long
Declare Function SENT_StopFastMsgTable Lib "USB2XXX.dll" (ByVal DevHandle As Long,ByVal Channel As Byte) As Long
Declare Function SENT_StartSPCMsgTable Lib "USB2XXX.dll" (ByVal DevHandle As Long,ByVal Channel As Byte, ByVal pSentMsg As Long, ByVal MsgNum As Long, ByVal SendTimes As Long) As Long
Declare Function SENT_UpdateSPCMsgTable Lib "USB2XXX.dll" (ByVal DevHandle As Long,ByVal Channel As Byte, ByVal StartMsgIndex As Byte,ByVal pSentMsg As Long, ByVal MsgNum As Long) As Long
Declare Function SENT_StopSPCMsgTable Lib "USB2XXX.dll" (ByVal DevHandle As Long,ByVal Channel As Byte) As Long
Declare Function SENT_StartSlowMsgTable Lib "USB2XXX.dll" (ByVal DevHandle As Long,ByVal Channel As Byte, ByVal pSentMsg As Long, ByVal MsgNum As Long, ByVal SendTimes As Long) As Long
Declare Function SENT_UpdateSlowMsgTable Lib "USB2XXX.dll" (ByVal DevHandle As Long,ByVal Channel As Byte, ByVal StartMsgIndex As Byte,ByVal pSentMsg As Long, ByVal MsgNum As Long) As Long
Declare Function SENT_StopSlowMsgTable Lib "USB2XXX.dll" (ByVal DevHandle As Long,ByVal Channel As Byte) As Long
Declare Function SENT_GetMsg Lib "USB2XXX.dll" (ByVal DevHandle As Long,ByVal Channel As Byte, ByVal pSentMsg As Long) As Long
Declare Function SENT_GetMsgWithSize Lib "USB2XXX.dll" (ByVal DevHandle As Long,ByVal Channel As Byte, ByVal pSentMsg As Long, ByVal BufSize As Long) As Long
Declare Function SENT_GetStartTime Lib "USB2XXX.dll" (ByVal DevHandle As Long,ByVal Channel As Byte) As Long
Declare Function SENT_ResetStartTime Lib "USB2XXX.dll" (ByVal DevHandle As Long,ByVal Channel As Byte) As Long
Declare Function SENT_Stop Lib "USB2XXX.dll" (ByVal DevHandle As Long,ByVal Channel As Byte) As Long
Declare Function SENT_MsgDecode(ByVal DataFormat As Byte,ByVal pSentMsg As Long,ByVal MsgNum As Long,ByVal pDataCh1 As Any, ByVal pDataCh2 As Any) As Long
Declare Function SENT_MsgDecodeEx(ByVal DataFormat As Byte, ByVal pSentMsg As Long, ByVal MsgNum As Long, ByVal pDataCh1 As Any, ByVal pDataCh2 As Any, ByVal pFC As Any, ByVal pDCC As Any) As Long



