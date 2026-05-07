unit usb2pwm;

interface

const
//定义函数返回错误代码
PWM_SUCCESS            = (0);   ///<函数执行成功
PWM_ERR_NOT_SUPPORT    = (-1);  ///<适配器不支持该函数
PWM_ERR_USB_WRITE_FAIL = (-2);  ///<USB写数据失败
PWM_ERR_USB_READ_FAIL  = (-3);  ///<USB读数据失败
PWM_ERR_CMD_FAIL       = (-4);  ///<命令执行失败
PWM_ERR_ARG            = (-5);  ///<传入函数参数异常

type
PPWM_CONFIG = ^PWM_CONFIG;
PWM_CONFIG = record
  Prescaler:Array[0..7] Of Word;  ///<预分频器
  Precision:Array[0..7] Of Word;  ///<占空比调节精度,实际频率 = PWM主频/(Prescaler*Precision)
  Pulse:Array[0..7] Of Word;      ///<占空比，实际占空比=(Pulse/Precision)*100%
  Phase:Array[0..7] Of Word;      ///<波形相位，取值0到Precision-1
  Polarity:Array[0..7] Of Byte;   ///<波形极性，取值0或者1
  ChannelMask:Byte;   ///<通道号，若要使能某个通道，则对应位为1，最低位对应通道0
end;

type
PPWM_CAP_DATA = ^PWM_CAP_DATA;
PWM_CAP_DATA = record
  LowValue:Word;///<低电平时间，单位为初始化时传入的时间精度值
  HighValue:Word;///<高电平时间，单位为初始化时传入的时间精度值
end;

function PWM_Init(DevHandle:LongWord; pConfig:PPWM_CONFIG):Integer; stdcall;
function PWM_Start(DevHandle:LongWord;ChannelMask:Byte;RunTimeUs:Longword):Integer; stdcall;
function PWM_SetPulse(DevHandle:LongWord;ChannelMask:Byte;pPulse:PWordArray):Integer; stdcall;
function PWM_SetPhase(DevHandle:LongWord;ChannelMask:Byte;pPhase:PWordArray):Integer; stdcall;
function PWM_SetFrequency(DevHandle:LongWord;ChannelMask:Byte;pPrescaler:PWordArray,pPrecision:PWordArray):Integer; stdcall;
function PWM_Stop(DevHandle:LongWord;ChannelMask:Byte);

function PWM2_Init(DevHandle:LongWord; ChannelIndex:Byte;Frequency:Longword;Polarity:Byte;Precision,DutyCycle:Word):Integer; stdcall;
function PWM2_Start(DevHandle:LongWord; ChannelIndex:Byte; RunTimeUs:Longword):Integer; stdcall;
function PWM2_SetDutyCycle(DevHandle:LongWord; ChannelIndex:Byte; DutyCycle:Word):Integer; stdcall;
function PWM2_SetFrequency(DevHandle:LongWord; ChannelIndex:Byte; Frequency:Longword;Precision:Word):Integer; stdcall;
function PWM2_Stop(DevHandle:LongWord;ChannelIndex:Byte):Integer; stdcall;

function PWM_CAP_Init(DevHandle:LongWord; Channel:Byte;TimePrecUs:Byte):Integer; stdcall;
function PWM_CAP_GetData(DevHandle:LongWord; Channel:Byte;pPWMData:PPWM_CAP_DATA):Integer; stdcall;
function PWM_CAP_GetAllData(DevHandle:LongWord; Channel:Byte;pPWMData:PPWM_CAP_DATA):Integer; stdcall;
function PWM_CAP_Stop(DevHandle:LongWord; Channel:Byte):Integer; stdcall;

implementation
function PWM_Init;external 'USB2XXX.dll' name 'PWM_Init';
function PWM_Start;external 'USB2XXX.dll' name 'PWM_Start';
function PWM_SetPulse;external 'USB2XXX.dll' name 'PWM_SetPulse';
function PWM_SetPhase;external 'USB2XXX.dll' name 'PWM_SetPhase';
function PWM_SetFrequency;external 'USB2XXX.dll' name 'PWM_SetFrequency';
function PWM_Stop;external 'USB2XXX.dll' name 'PWM_Stop';

function PWM2_Init;external 'USB2XXX.dll' name 'PWM2_Init';
function PWM2_Start;external 'USB2XXX.dll' name 'PWM2_Start';
function PWM2_SetDutyCycle;external 'USB2XXX.dll' name 'PWM2_SetDutyCycle';
function PWM2_SetFrequency;external 'USB2XXX.dll' name 'PWM2_SetFrequency';
function PWM2_Stop;external 'USB2XXX.dll' name 'PWM2_Stop';

function PWM_CAP_Init;external 'USB2XXX.dll' name 'PWM_CAP_Init';
function PWM_CAP_GetData;external 'USB2XXX.dll' name 'PWM_CAP_GetData';
function PWM_CAP_GetAllData;external 'USB2XXX.dll' name 'PWM_CAP_GetAllData';
function PWM_CAP_Stop;external 'USB2XXX.dll' name 'PWM_CAP_Stop';
end.
