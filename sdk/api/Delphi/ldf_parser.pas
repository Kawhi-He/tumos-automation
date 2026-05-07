unit ldf_parser;

interface

const
//定义函数返回错误代码
LDF_PARSER_OK                =   0;///<函数执行成功
LDF_PARSER_FILE_OPEN         =(-1);///<打开文件失败
LDF_PARSER_FILE_FORMAT       =(-2);///<文件格式错误
LDF_PARSER_DEV_DISCONNECT    =(-3);///<设备未连接
LDF_PARSER_HANDLE_ERROR      =(-4);///<文件解析句柄错误
LDF_PARSER_GET_INFO_ERROR    =(-5);///<读取信息错误
LDF_PARSER_DATA_ERROR        =(-6);///<数据错误
LDF_PARSER_SLAVE_NACK        =(-7);///<从机无应答数据


function LDF_ParserFile(DevHandle:Integer;LINIndex:Integer;isMaster:Byte;pLDFFileName:PByte):Int64;stdcall;
function LDF_GetProtocolVersion(LDFHandle:Int64):Integer;stdcall;
function LDF_GetLINSpeed(LDFHandle:Int64):Integer;stdcall;
function LDF_GetFrameQuantity(LDFHandle:Int64):Integer;stdcall;
function LDF_GetFrameName(LDFHandle:Int64;index:Integer;pFrameName:PByte):Integer;stdcall;
function LDF_GetFrameSignalQuantity(LDFHandle:Int64;pFrameName:PByte):Integer;stdcall;
function LDF_GetFrameSignalName(LDFHandle:Int64;pFrameName:PByte;index:Integer;pSignalName:PByte):Integer;stdcall;
function LDF_SetSignalValue(LDFHandle:Int64;pFrameName:PByte;pSignalName:PByte;Value:Double):Integer;stdcall;
function LDF_GetSignalValue(LDFHandle:Int64;pFrameName:PByte;pSignalName:PByte;pValue:PDouble):Integer;stdcall;
function LDF_GetSignalValueStr(LDFHandle:Int64;pFrameName:PByte;pSignalName:PByte;pValueStr:PByte):Integer;stdcall;
function LDF_SetFrameRawValue(LDFHandle:Int64;pFrameName:PByte; pRawData:PByte):Integer;stdcall;
function LDF_GetFrameRawValue(LDFHandle:Int64;pFrameName:PByte;pRawData:PByte):Integer;stdcall;
function LDF_GetFramePublisher(LDFHandle:Int64;pFrameName:PByte;pPublisher:PByte):Integer;stdcall;
function LDF_GetMasterName(LDFHandle:Int64;pMasterName:PByte):Integer;stdcall;
function LDF_GetSchQuantity(LDFHandle:Int64):Integer;stdcall;
function LDF_GetSchName(LDFHandle:Int64;index:Integer;pSchName:PByte):Integer;stdcall;
function LDF_GetSchFrameQuantity(LDFHandle:Int64;pSchName:PByte):Integer;stdcall;
function LDF_GetSchFrameName(LDFHandle:Int64;pSchName:PByte;index:Integer;pFrameName:PByte):Integer;stdcall;
function LDF_ExeFrameToBus(LDFHandle:Int64;pFrameName:PByte;FillBitValue:Byte):Integer;stdcall;
function LDF_ExeSchToBus(LDFHandle:Int64;pSchName:PByte;FillBitValue:Byte):Integer;stdcall;
function LDF_SetSchToTable(LDFHandle:Int64;pSchName:PByte;FillBitValue:Byte):Integer;stdcall;
function LDF_GetRawMsg(LDFHandle:Int64;pLINMsg:PLIN_EX_MSG;BufferSize:Integer):Integer;stdcall;

implementation
function LDF_ParserFile;external 'USB2XXX.dll' name 'LDF_ParserFile';
function LDF_GetProtocolVersion;external 'USB2XXX.dll' name 'LDF_GetProtocolVersion';
function LDF_GetLINSpeed;external 'USB2XXX.dll' name 'LDF_GetLINSpeed';
function LDF_GetFrameQuantity;external 'USB2XXX.dll' name 'LDF_GetFrameQuantity';
function LDF_GetFrameName;external 'USB2XXX.dll' name 'LDF_GetFrameName';
function LDF_GetFrameSignalQuantity;external 'USB2XXX.dll' name 'LDF_GetFrameSignalQuantity';
function LDF_GetFrameSignalName;external 'USB2XXX.dll' name 'LDF_GetFrameSignalName';
function LDF_SetSignalValue;external 'USB2XXX.dll' name 'LDF_SetSignalValue';
function LDF_GetSignalValue;external 'USB2XXX.dll' name 'LDF_GetSignalValue';
function LDF_GetSignalValueStr;external 'USB2XXX.dll' name 'LDF_GetSignalValueStr';
function LDF_SetFrameRawValue;external 'USB2XXX.dll' name 'LDF_SetFrameRawValue';
function LDF_GetFrameRawValue;external 'USB2XXX.dll' name 'LDF_GetFrameRawValue';
function LDF_GetFramePublisher;external 'USB2XXX.dll' name 'LDF_GetFramePublisher';
function LDF_GetMasterName;external 'USB2XXX.dll' name 'LDF_GetMasterName';
function LDF_GetSchQuantity;external 'USB2XXX.dll' name 'LDF_GetSchQuantity';
function LDF_GetSchName;external 'USB2XXX.dll' name 'LDF_GetSchName';
function LDF_GetSchFrameQuantity;external 'USB2XXX.dll' name 'LDF_GetSchFrameQuantity';
function LDF_GetSchFrameName;external 'USB2XXX.dll' name 'LDF_GetSchFrameName';
function LDF_ExeFrameToBus;external 'USB2XXX.dll' name 'LDF_ExeFrameToBus';
function LDF_ExeSchToBus;external 'USB2XXX.dll' name 'LDF_ExeSchToBus';
function LDF_SetSchToTable;external 'USB2XXX.dll' name 'LDF_SetSchToTable';
function LDF_GetRawMsg;external 'USB2XXX.dll' name 'LDF_GetRawMsg';
end.
