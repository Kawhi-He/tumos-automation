using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using System.Runtime.InteropServices;
//注意：使用这些函数需要1.5.30及以上的固件才支持
namespace USB2XXX
{
    class USB2SIF
    {
        //定义函数返回错误代码
        public const Int32 SIF_SUCCESS            = (0);   //函数执行成功
        public const Int32 SIF_ERR_NOT_SUPPORT    = (-1);  //适配器不支持该函数
        public const Int32 SIF_ERR_USB_WRITE_FAIL = (-2);  //USB写数据失败
        public const Int32 SIF_ERR_USB_READ_FAIL  = (-3);  //USB读数据失败
        public const Int32 SIF_ERR_CMD_FAIL       = (-4);  //命令执行失败
        public const Int32 SIF_ERR_PARAMETER     = (-5);  //该通道未初始化
        public const Int32 SIF_ERR_MSG_TYPE      = (-6);  //当前函数不支持该消息类型
        //SIF主从模式定义
        public const Byte SIF_MASTER      =  0x01; ///<主机模式，用于模拟主节点发送数据
        public const Byte SIF_SLAVE       =  0x00; ///<从机模式，用于监控SIF主机发送出来的数据
        public const Byte SIF_TX          =  0x80; ///<发送帧标志
        //SIF帧标志定义
        public const Byte SIF_FLAGS_TX           = 0x80;
        public const Byte SIF_FLAGS_CRC_ERR      = 0x04;
        //SIF总线空闲电平
        public const Byte SIF_IDLE_HIGH    = 1; ///<总线空闲时为高电平，数据输出低电平脉冲
        public const Byte SIF_IDLE_LOW     = 0; ///<总线空闲时为低电平，数据输出高电平脉冲

        //SIF初始化结构定义
        [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Ansi)]  
        public struct SIF_CONFIG
        {
            [MarshalAs(UnmanagedType.U2)]
            public UInt16  SyncLowTimeUs;    //同步段低电平时间，单位为微秒
            [MarshalAs(UnmanagedType.U2)]
            public UInt16 SyncHighTimeUs;	  //同步段高电平时间，单位为微秒
            [MarshalAs(UnmanagedType.U2)]
            public UInt16 Data0HighTimeUs;	  //逻辑0高电平时间，单位为微秒
            [MarshalAs(UnmanagedType.U2)]
            public UInt16 Data0LowTimeUs;	  //逻辑0低电平时间，单位为微秒
            [MarshalAs(UnmanagedType.U2)]
            public UInt16 Data1HighTimeUs;	  //逻辑1高电平时间，单位为微秒
            [MarshalAs(UnmanagedType.U2)]
            public UInt16 Data1LowTimeUs;	  //逻辑1低电平时间，单位为微秒
            [MarshalAs(UnmanagedType.U1)]
            public Byte MasterMode;          //0-从机模式，用于监控SIF数据，1-主机模式，用于发送数据
            [MarshalAs(UnmanagedType.U1)]
            public Byte IdleLevel;           //总线空闲状态，0-空闲低电平，1-空闲高电平
            [MarshalAs(UnmanagedType.U1)]
            public Byte VbatOut;              //0-不输出电压，1-输出12V，2-输出5V
            [MarshalAs(UnmanagedType.U1)]
            public Byte MaxDLC;			//包含校验在内的最大数据段字节数,最大不能超过20
            [MarshalAs(UnmanagedType.U1)]
            public Byte MsbFirst;		//先输出高位,0-先输出低位，1-先输出高位
            [MarshalAs(UnmanagedType.U1)]
            public Byte CheckType;  //校验算法，0-和校验，1-异或校验
        }

        //LIN数据帧格式定义
        [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Ansi)]
        public struct SIF_MSG
        {
            [MarshalAs(UnmanagedType.U4)]
            public UInt32  Timestamp;    //接收到信息帧时的时间标识，从SIF控制器初始化开始计时。单位为ms
            [MarshalAs(UnmanagedType.U1)]
            public Byte TimestampHigh;	    //时间戳高位
            [MarshalAs(UnmanagedType.U1)]
            public Byte Flags;    //bit7-发送帧标志，bit[6..4]-通道号，bit3-CRC错误标志
            [MarshalAs(UnmanagedType.U1)]
            public Byte Res0;			//保留
            [MarshalAs(UnmanagedType.U1)]
            public Byte DataLen;			//数据域包含的有效数据字节数，不含校验
            [MarshalAs(UnmanagedType.ByValArray, SizeConst = 20, ArraySubType = UnmanagedType.U1)]
            public Byte[] Data;	    //数据
        }
        //初始化
        [DllImport("USB2XXX.dll")]
        public static extern Int32  SIF_Init(Int32 DevHandle, Byte Channel, ref SIF_CONFIG pConfig);
        [DllImport("USB2XXX.dll")]
        public static extern Int32  SIF_SendMsg(Int32 DevHandle, Byte Channel, SIF_MSG[] pSIFMsg, UInt32 MsgNum);
        [DllImport("USB2XXX.dll")]
        public static extern Int32  SIF_StartMsgTable(Int32 DevHandle, Byte Channel, SIF_MSG[] pSIFMsg, UInt32 MsgNum, UInt32 SendTimes);
        [DllImport("USB2XXX.dll")]
        public static extern Int32  SIF_UpdateMsgTable(Int32 DevHandle, Byte Channel, Byte StartMsgIndex, SIF_MSG[] pSIFMsg, UInt32 MsgNum);
        [DllImport("USB2XXX.dll")]
        public static extern Int32  SIF_StopMsgTable(Int32 DevHandle, Byte Channel);
        [DllImport("USB2XXX.dll")]
        public static extern Int32  SIF_GetMsg(Int32 DevHandle, Byte Channel, IntPtr pSIFMsg);
        [DllImport("USB2XXX.dll")]
        public static extern Int32  SIF_GetMsgWithSize(Int32 DevHandle, Byte Channel, IntPtr pSIFMsg, UInt32 BufSize);
        [DllImport("USB2XXX.dll")]
        public static extern Int64  SIF_GetStartTime(Int32 DevHandle, Byte Channel);
        [DllImport("USB2XXX.dll")]
        public static extern Int32 SIF_ResetStartTime(Int32 DevHandle, Byte Channel);
        [DllImport("USB2XXX.dll")]
        public static extern Int32  SIF_Stop(Int32 DevHandle, Byte Channel);
    }
}
