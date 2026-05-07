Imports System.Runtime.InteropServices
Module ldf_parser

    Public Const LDF_PARSER_OK As Int32 = 0
    Public Const LDF_PARSER_FILE_OPEN As Int32 = -1
    Public Const LDF_PARSER_FILE_FORMAT As Int32 = -2
    Public Const LDF_PARSER_DEV_DISCONNECT As Int32 = -3
    Public Const LDF_PARSER_HANDLE_ERROR As Int32 = -4
    Public Const LDF_PARSER_GET_INFO_ERROR As Int32 = -5
    Public Const LDF_PARSER_DATA_ERROR As Int32 = -6
    Public Const LDF_PARSER_SLAVE_NACK As Int32 = -7

    Declare Function LDF_ParserFile Lib "USB2XXX.dll" (ByVal DevHandle As UInt32, ByVal LINIndex As UInt32,ByVal isMaster As Byte,ByVal pLDFFileName As String) As UInt64
    Declare Function LDF_GetProtocolVersion Lib "USB2XXX.dll" (ByVal LDFHandle As UInt64) As Int32
    Declare Function LDF_GetLINSpeed Lib "USB2XXX.dll" (ByVal LDFHandle As UInt64) As Int32
    Declare Function LDF_GetFrameQuantity Lib "USB2XXX.dll" (ByVal LDFHandle As UInt64) As Int32
    Declare Function LDF_GetFrameName Lib "USB2XXX.dll" (ByVal LDFHandle As UInt64, ByVal index As Int32, ByVal pMsgName As String) As Int32
	Declare Function LDF_GetFrameNameByID Lib "USB2XXX.dll" (ByVal LDFHandle As UInt64, ByVal ID As UInt32, ByVal pFrameName As String) As Int32
	
    Declare Function LDF_GetFrameSignalQuantity Lib "USB2XXX.dll" (ByVal LDFHandle As UInt64, ByVal pFrameName As String) As Int32
    Declare Function LDF_GetFrameSignalName Lib "USB2XXX.dll" (ByVal LDFHandle As UInt64, ByVal pFrameName As String, ByVal index As Int32, ByVal pSignalName As String) As Int32
    '设置信号值
    Declare Function LDF_SetSignalValue Lib "USB2XXX.dll" (ByVal LDFHandle As UInt64, ByVal pFrameName As String, ByVal pSignalName As String, ByVal Value As double) As Int32
    '获取信号值
    Declare Function LDF_GetSignalValue Lib "USB2XXX.dll" (ByVal LDFHandle As UInt64, ByVal pFrameName As String, ByVal pSignalName As String, ByRef pValue As double) As Int32
    Declare Function LDF_GetSignalValueStr Lib "USB2XXX.dll" (ByVal LDFHandle As UInt64, ByVal pMsgName As String, ByVal pSignalName As String, ByVal pValueStr As String) As Int32
    '设置原始数据到解析器里面，设置之后就可以获取到信号值了
    Declare Function LDF_SetFrameRawValue Lib "USB2XXX.dll" (ByVal LDFHandle As UInt64, ByVal pFrameName As String,ByVal pRawData As Byte()) As Int32
    Declare Function LDF_SyncMsgToValue Lib "USB2XXX.dll" (ByVal LDFHandle As UInt64, ByVal pLINMsg As LIN_EX_MSG(), ByVal MsgLen As Int32) As Int32
    '从解析器里面获取原始数据
    Declare Function LDF_GetFrameRawValue Lib "USB2XXX.dll" (ByVal LDFHandle As UInt64, ByVal pFrameName As String, <Out()> ByVal pRawData As Byte()) As Int32

    Declare Function LDF_GetFramePublisher Lib "USB2XXX.dll" (ByVal LDFHandle As UInt64, ByVal pFrameName As String, ByVal pPublisher As String) As Int32
    Declare Function LDF_GetMasterName Lib "USB2XXX.dll" (ByVal LDFHandle As UInt64, ByVal pMasterName As String) As Int32
    Declare Function LDF_GetSchQuantity Lib "USB2XXX.dll" (ByVal LDFHandle As UInt64) As Int32
    Declare Function LDF_GetSchName Lib "USB2XXX.dll" (ByVal LDFHandle As UInt64,ByVal index As Int32,ByVal pSchName As String) As Int32
    Declare Function LDF_GetSchFrameQuantity Lib "USB2XXX.dll" (ByVal LDFHandle As UInt64, ByVal pSchName As String) As Int32
    Declare Function LDF_GetSchFrameName Lib "USB2XXX.dll" (ByVal LDFHandle As UInt64, ByVal pSchName As String,ByVal index As Int32,ByVal pFrameName As String) As Int32
    '执行帧到总线，若该帧的发布者是主机，那么就是主机写数据，否则就是主机读数据
    Declare Function LDF_ExeFrameToBus Lib "USB2XXX.dll" (ByVal LDFHandle As UInt64, ByVal pFrameName As String,ByVal FillBitValue As Byte) As Int32
    Declare Function LDF_ExeSchToBus Lib "USB2XXX.dll" (ByVal LDFHandle As UInt64, ByVal pSchName As String,ByVal FillBitValue As Byte) As Int32
    Declare Function LDF_SetSchToTable Lib "USB2XXX.dll" (ByVal LDFHandle As UInt64, ByVal pSchName As String,ByVal FillBitValue As Byte) As Int32
    Declare Function LDF_GetRawMsg Lib "USB2XXX.dll" (ByVal LDFHandle As UInt64, ByVal pLINMsg As LIN_EX_MSG(),ByVal BufferSize As Int32) As Int32
    Declare Function LDF_StopSchTable Lib "USB2XXX.dll" (ByVal LDFHandle As UInt64) As Int32
    Declare Function LDF_Release Lib "USB2XXX.dll" (ByVal LDFHandle As UInt64) As Int32
End Module
