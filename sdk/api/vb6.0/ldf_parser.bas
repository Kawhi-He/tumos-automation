Attribute VB_Name = "ldf_parser"
Public Const LDF_PARSER_OK               As Long = (0)
Public Const LDF_PARSER_FILE_OPEN        As Long = (-1)
Public Const LDF_PARSER_FILE_FORMAT      As Long = (-2)
Public Const LDF_PARSER_DEV_DISCONNECT   As Long = (-3)
Public Const LDF_PARSER_HANDLE_ERROR     As Long = (-4)
Public Const LDF_PARSER_GET_INFO_ERROR   As Long = (-5)
Public Const LDF_PARSER_DATA_ERROR       As Long = (-6)
Public Const LDF_PARSER_SLAVE_NACK       As Long = (-7)

Declare Function LDF_ParserFile Lib "USB2XXX.dll" (ByVal DevHandle As Long, ByVal LINIndex As Long, ByVal isMaster As Byte, ByVal pLDFFileName As Any) As Currency
Declare Function LDF_GetProtocolVersion Lib "USB2XXX.dll" (ByVal LDFHandle As Currency) As Long
Declare Function LDF_GetLINSpeed Lib "USB2XXX.dll" (ByVal LDFHandle As Currency) As Long
Declare Function LDF_GetFrameQuantity Lib "USB2XXX.dll" (ByVal LDFHandle As Currency) As Long
Declare Function LDF_GetFrameName Lib "USB2XXX.dll" (ByVal LDFHandle As Currency, ByVal index As Long, ByVal pFrameName As Any) As Long
Declare Function LDF_GetFrameSignalQuantity Lib "USB2XXX.dll" (ByVal LDFHandle As Currency, ByVal pFrameName As Any) As Long
Declare Function LDF_GetFrameSignalName Lib "USB2XXX.dll" (ByVal LDFHandle As Currency, ByVal pFrameName As Any, ByVal index As Long, ByVal pSignalName As Any) As Long
Declare Function LDF_SetSignalValue Lib "USB2XXX.dll" (ByVal LDFHandle As Currency, ByVal pFrameName As Any, ByVal pSignalName As Any, ByVal Value As Double) As Long
Declare Function LDF_GetSignalValue Lib "USB2XXX.dll" (ByVal LDFHandle As Currency, ByVal pFrameName As Any, ByVal pSignalName As Any, ByVal pValue As Any) As Long
Declare Function LDF_GetSignalValueStr Lib "USB2XXX.dll" (ByVal LDFHandle As Currency, ByVal pFrameName As Any, ByVal pSignalName As Any, ByVal pValueStr As Any) As Long
Declare Function LDF_SetFrameRawValue Lib "USB2XXX.dll" (ByVal LDFHandle As Currency, ByVal pFrameName As Any, ByVal pRawData As Any) As Long
Declare Function LDF_GetFrameRawValue Lib "USB2XXX.dll" (ByVal LDFHandle As Currency, ByVal pFrameName As Any, ByVal pRawData As Any) As Long
Declare Function LDF_GetFramePublisher Lib "USB2XXX.dll" (ByVal LDFHandle As Currency, ByVal pFrameName As Any, ByVal pPublisher As Any) As Long
Declare Function LDF_GetMasterName Lib "USB2XXX.dll" (ByVal LDFHandle As Currency,  ByVal pMasterName As Any) As Long
Declare Function LDF_GetSchQuantity Lib "USB2XXX.dll" (ByVal LDFHandle As Currency) As Long
Declare Function LDF_GetSchName Lib "USB2XXX.dll" (ByVal LDFHandle As Currency, ByVal index As Long, ByVal pSchName As Any) As Long
Declare Function LDF_GetSchFrameQuantity Lib "USB2XXX.dll" (ByVal LDFHandle As Currency, ByVal pSchName As Any) As Long
Declare Function LDF_GetSchFrameName Lib "USB2XXX.dll" (ByVal LDFHandle As Currency, ByVal pSchName As Any, ByVal index As Long, ByVal pFrameName As Any) As Long
Declare Function LDF_ExeFrameToBus Lib "USB2XXX.dll" (ByVal LDFHandle As Currency, ByVal pFrameName As Any, ByVal FillBitValue As Byte) As Long
Declare Function LDF_ExeSchToBus Lib "USB2XXX.dll" (ByVal LDFHandle As Currency, ByVal pSchName As Any, ByVal FillBitValue As Byte) As Long
Declare Function LDF_SetSchToTable Lib "USB2XXX.dll" (ByVal LDFHandle As Currency, ByVal pSchName As Any, ByVal FillBitValue As Byte) As Long
Declare Function LDF_GetRawMsg Lib "USB2XXX.dll" (ByVal LDFHandle As Currency, ByVal pLINMsg  As Any, ByVal BufferSize As Long) As Long

