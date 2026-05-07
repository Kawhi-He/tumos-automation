Attribute VB_Name = "dbc_parser"
Public Const DBC_PARSER_OK               As Long = (0)
Public Const DBC_PARSER_FILE_OPEN        As Long = (-1)
Public Const DBC_PARSER_FILE_FORMAT      As Long = (-2)
Public Const DBC_PARSER_DEV_DISCONNECT   As Long = (-3)
Public Const DBC_PARSER_HANDLE_ERROR     As Long = (-4)
Public Const DBC_PARSER_GET_INFO_ERROR   As Long = (-5)
Public Const DBC_PARSER_DATA_ERROR       As Long = (-6)


Declare Function DBC_ParserFile Lib "USB2XXX.dll" (ByVal DevHandle As Long, ByVal isMaster As Byte, ByVal pDBCFileName As Any) As Currency
Declare Function DBC_GetMsgQuantity Lib "USB2XXX.dll" (ByVal DBCHandle As Currency) As Long
Declare Function DBC_GetMsgName Lib "USB2XXX.dll" (ByVal DBCHandle As Currency, ByVal index As Long, ByVal pMsgName As Any) As Long
Declare Function DBC_GetMsgNameByID Lib "USB2XXX.dll" (ByVal DBCHandle As Currency, ByVal ID As Long, ByVal pMsgName As Any) As Long
Declare Function DBC_GetMsgIDByName Lib "USB2XXX.dll" (ByVal DBCHandle As Currency, ByVal pMsgName As Any) As Long
Declare Function DBC_GetMsgSignalQuantity Lib "USB2XXX.dll" (ByVal DBCHandle As Currency, ByVal pMsgName As Any) As Long
Declare Function DBC_GetMsgSignalName Lib "USB2XXX.dll" (ByVal DBCHandle As Currency, ByVal pMsgName As Any, ByVal index As Long, ByVal pSignalName As Any) As Long
Declare Function DBC_GetMsgPublisher Lib "USB2XXX.dll" (ByVal DBCHandle As Currency, ByVal pMsgName As Any, ByVal pPublisher As Any) As Long
Declare Function DBC_SetSignalValue Lib "USB2XXX.dll" (ByVal DBCHandle As Currency, ByVal pMsgName As Any, ByVal pSignalName As Any, ByVal Value As Double) As Long
Declare Function DBC_GetSignalValue Lib "USB2XXX.dll" (ByVal DBCHandle As Currency, ByVal pMsgName As Any, ByVal pSignalName As Any, ByVal pValue As Any) As Long
Declare Function DBC_GetSignalValueStr Lib "USB2XXX.dll" (ByVal DBCHandle As Currency, ByVal pMsgName As Any, ByVal pSignalName As Any, ByVal pValueStr As Any) As Long
Declare Function DBC_SyncCANMsgToValue Lib "USB2XXX.dll" (ByVal DBCHandle As Currency, ByVal pCANMsg As Any,ByVal MsgLen As Long) As Long
Declare Function DBC_SyncCANFDMsgToValue Lib "USB2XXX.dll" (ByVal DBCHandle As Currency, ByVal pCANFDMsg As Any, ByVal MsgLen As Long) As Long
Declare Function DBC_SyncValueToCANMsg Lib "USB2XXX.dll" (ByVal DBCHandle As Currency, ByVal pMsgName As Any, ByVal pCANMsg As Any) As Long
Declare Function DBC_SyncValueToCANFDMsg Lib "USB2XXX.dll" (ByVal DBCHandle As Currency, ByVal pMsgName As Any, ByVal pCANFDMsg As Any) As Long


