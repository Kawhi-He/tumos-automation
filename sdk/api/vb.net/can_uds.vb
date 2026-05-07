Imports System.Runtime.InteropServices
'注意：使用这些函数需要1.5.30及以上的固件才支持
Module can_uds
    '定义函数返回错误代码
    Public Const CAN_UDS_OK As Int32 = (0)
    Public Const CAN_UDS_OK           As Int32 = 0       '函数执行成功
    Public Const CAN_UDS_TRAN_USB     As Int32 =  -98    'USB数据传输出错
    Public Const CAN_UDS_TRAN_CAN     As Int32 =   -99   'CAN数据传输失败
    Public Const CAN_UDS_TIMEOUT_A    As Int32 =   -100  '超时错误
    Public Const CAN_UDS_TIMEOUT_Bs   As Int32 =   -101  '超时错误
    Public Const CAN_UDS_TIMEOUT_Cr   As Int32 =   -102  '超时错误
    Public Const CAN_UDS_WRONG_SN     As Int32 =   -103  '检测到数据不符合UDS协议
    Public Const CAN_UDS_INVALID_FS   As Int32 =   -104  '检测到数据不符合UDS协议
    Public Const CAN_UDS_UNEXP_PDU    As Int32 =   -105  '检测到数据不符合UDS协议
    Public Const CAN_UDS_WFT_OVRN     As Int32 =   -106  '检测到数据不符合UDS协议
    Public Const CAN_UDS_BUFFER_OVFLW As Int32 =   -107  '缓冲区溢出
    Public Const CAN_UDS_ERROR        As Int32 =   -108  '其他错误
    'UDS标志定义
    Public Const  CAN_UDS_EXT          As Byte =  &H01    '帧类型为扩展帧
    Public Const  CAN_UDS_FDF          As Byte =  &H02    '使用CANFD帧发送数据
    Public Const  CAN_UDS_BRS          As Byte =  &H04    '使用CANFD加速帧发送数据
    Public Const  CAN_UDS_ADLC         As Byte =  &H80    '根据发送数据长度自适应DLC长度，仅用于CANFD帧或者CANFD加速帧
    'UDS数据收发信息定义
    Public Structure CAN_UDS_ADDR
        Dim ReqID As UInt32 '请求报文ID。
        Dim ResID As UInt32 '应答报文ID。
        Dim Flag As Byte    'bit[0]-帧类型(0-标准帧，1-扩展帧),bit[1]-FDF(0-普通CAN帧，1-CANFD帧),bit[2]-BRS(0-CANFD帧不加速，1-CANFD帧加速),bit[7]-自动根据发送数据长度选择最合适的DLC值
        Dim AddrFormats As Byte '0-normal, 1-extended ,2-mixed
        Dim AddrExt As Byte '当AddrFormats不为normal时，该数据放到CAN数据域第1字节
        Dim MaxDLC As Byte '普通CAN设置为8，CANFD帧可以最大设置为64
    End Structure
    'CAN UDS初始化结构体
    Public Structure CAN_UDS_CONFIG
        Dim STmin As Byte     '连续帧间隔时间，单位为ms，如果设置为0则根据对方返回的流控帧里面参数为准
        Dim BlockSize As Byte '收到流控帧后，连续发送帧的个数，如果设置为0则以流控帧返回的参数为准
        Dim FillByte As Byte  '发送数据时未用到的字节填充数据
        Dim _Res0 As Byte     '保留不用
        Dim N_Bs As UInt32    '发送首帧后，等待流控帧的最大超时参数，单位为毫秒,如果设置为0，则底层强制配置为1000
    End Structure

    Declare Function CAN_UDS_Config Lib "USB2XXX.dll" (ByVal DevHandle As UInt32, ByVal CANIndex As Byte, ByRef pUDSConfig As CAN_UDS_CONFIG) As Int32
    Declare Function CAN_UDS_Request Lib "USB2XXX.dll" (ByVal DevHandle As UInt32,ByVal CANIndex As Byte,ByRef pUDSAddr As CAN_UDS_ADDR,<[In]()> ByVal pReqData As Byte(),ByVal DataLen As UInt32) As Int32
    Declare Function CAN_UDS_Response Lib "USB2XXX.dll" (ByVal DevHandle As UInt32,ByVal CANIndex As Byte,ByRef pUDSAddr As CAN_UDS_ADDR,<[Out]()> ByVal pResData As Byte(),ByVal TimeOutMs As UInt32) As Int32

End Module
