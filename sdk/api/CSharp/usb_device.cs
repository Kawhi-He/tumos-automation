using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using System.Runtime.InteropServices;

namespace USB2XXX
{
    class USB_DEVICE
    {
        //定义电压输出值
        public const Byte POWER_LEVEL_NONE = 0;	//不输出
        public const Byte POWER_LEVEL_1V8 = 1;	//输出1.8V
        public const Byte POWER_LEVEL_2V5 = 2;	//输出2.5V
        public const Byte POWER_LEVEL_3V3 = 3;	//输出3.3V
        public const Byte POWER_LEVEL_5V0 = 4;	//输出5.0V
        //设备信息定义
        public struct DEVICE_INFO
        {
            [MarshalAs(UnmanagedType.ByValArray, SizeConst = 32)]
            public Byte[] FirmwareName;   //固件名称字符串
            [MarshalAs(UnmanagedType.ByValArray, SizeConst = 32)]
            public Byte[]   BuildDate;    //固件编译时间字符串
            public UInt32 HardwareVersion;//硬件版本号
            public UInt32 FirmwareVersion;//固件版本号
            [MarshalAs(UnmanagedType.ByValArray, SizeConst = 3)]
            public UInt32[] SerialNumber; //适配器序列号
            public UInt32 Functions;      //适配器当前具备的功能
        }
        //设备固件信息定义
        public struct HARDWARE_INFO
        {
            [MarshalAs(UnmanagedType.ByValArray, SizeConst = 16)]
            public Byte[] McuModel;//主芯片型号
            [MarshalAs(UnmanagedType.ByValArray, SizeConst = 16)]
            public Byte[] ProductModel;//产品型号
            public UInt32 Version;//硬件版本号
            public Byte CANChannelNum;//CAN通道数
            public Byte LINChannelNum;//LIN通道数
            public Byte PWMChannelNum;//PWM通道数，包含LIN和DO可输出的
            public Byte HaveCANFD;//是否支持CANFD功能

            public Byte DIChannelNum;//独立DI通道数，不包含LIN通道
            public Byte DOChannelNum;//独立DO通道数，不包含LIN通道
            public Byte HaveIsolation;//是否支持电磁隔离
            public Byte ExPowerSupply;//是否支持外部电源供电

            public Byte IsOEM;//是客户定制版本吗
            public Byte EECapacity;//EEPROM支持容量，单位为KByte,0表示没有EEPROM
            public Byte SPIFlashCapacity;//Flash容量，单位为MByte,0表示没有Flash
            public Byte TFCardSupport;//是否支持TF卡安装

            [MarshalAs(UnmanagedType.ByValArray, SizeConst = 12)]
            public Byte[] ProductionDate;//生产日期

            public Byte USBControl;//支持通过USB控制
            public Byte SerialControl;//支持串口控制
            public Byte EthControl;//支持网口控制
            public Byte VbatChannel;//可以控制的VBAT输出通道数
        }
        //方法定义
        /**
          * @brief  初始化USB设备，并扫描设备连接数，必须调用
          * @param  pDevHandle 每个设备的设备号存储地址
          * @retval 扫描到的设备数量
          */
        [DllImport("USB2XXX.dll")]
        public static extern Int32 USB_ScanDevice(Int32[] pDevHandle);
        /**
          * @brief  打开设备，必须调用
          * @param  DevHandle 设备索引号
          * @retval 打开设备的状态,0-失败，1-成功
          */
        [DllImport("USB2XXX.dll")]
        public static extern byte USB_OpenDevice(Int32 DevHandle);
        /**
          * @brief  关闭设备
          * @param  DevHandle 设备索引号
          * @retval 关闭设备的状态,0-失败，1-成功
          */
        [DllImport("USB2XXX.dll")]
        public static extern byte USB_CloseDevice(Int32 DevHandle);
        /**
          * @brief  复位设备程序，复位后需要重新调用USB_ScanDevice，USB_OpenDevice函数
          * @param  DevHandle 设备索引号
          * @retval 复位设备的状态,0-失败，1-成功
          */
        [DllImport("USB2XXX.dll")]
        public static extern byte USB_ResetDevice(Int32 DevHandle);

        /**
          * @brief  检测到USB断开连接后，重新连接设备
          * @param  DevHandle 设备号
          * @retval 重连状态,0-失败，1-成功
          */
        [DllImport("USB2XXX.dll")]
        public static extern byte USB_RetryConnect(Int32 DevHandle);

        /**
          * @brief  检测到USB断开连接后，重新连接设备
          * @param  DevHandle 设备号
          * @param  TimeOutMs 重连超时时间，单位为毫秒
          * @retval 重连状态,0-失败，1-成功
          */
        [DllImport("USB2XXX.dll")]
        public static extern byte USB_WaitResume(Int32 DevHandle,Int32 TimeOutMs);

        /**
          * @brief  获取设备信息，比如设备名称，固件版本号，设备序号，设备功能说明字符串等
          * @param  DevHandle 设备索引号
          * @param  pDevInfo 设备信息存储结构体指针
          * @param  pFunctionStr 设备功能说明字符串
          * @retval 获取设备信息的状态,0-失败，1-成功
          */
        [DllImport("USB2XXX.dll")]
        public static extern byte DEV_GetDeviceInfo(Int32 DevHandle, ref DEVICE_INFO pDevInfo, StringBuilder pFunctionStr);
        /**
          * @brief  获取设备硬件信息，比如设备型号，生产日期，主芯片型号等
          * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
          * @param  pHardwareInfo 设备硬件信息存储结构体指针
          * @return 获取设备硬件信息的状态
          * @retval 0 获取设备硬件信息失败
          * @retval 1 获取设备硬件信息成功
          * @attention 老版本设备由于没有写入硬件信息到设备，所以无法获取到硬件信息
          */
          [DllImport("USB2XXX.dll")]
        public static extern byte DEV_GetHardwareInfo(Int32 DevHandle, ref HARDWARE_INFO pHardwareInfo);
        /**
          * @brief  擦出用户区数据
          * @param  DevHandle 设备索引号
          * @retval 用户区数据擦出状态
          */
        [DllImport("USB2XXX.dll")]
        public static extern byte DEV_EraseUserData(Int32 DevHandle);
        /**
         * @brief  擦出指定扇区的用户数据
         * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
         * @param  StartAddr 扇区起始地址
         * @return 擦出数据状态
         * @retval 0 擦出用户区数据失败
         * @retval 1 擦出用户区数据成功
         */
         [DllImport("USB2XXX.dll")]
         public static extern byte DEV_EraseUserDataSector(Int32 DevHandle, Int32 StartAddr);
        /**
          * @brief  向用户区域写入用户自定义数据，写入数据之前需要调用擦出函数将数据擦出
          * @param  DevHandle 设备索引号
          * @param  OffsetAddr 数据写入偏移地址，起始地址为0x00，用户区总容量为0x10000字节，也就是64KBye
          * @param  pWriteData 用户数据缓冲区首地址
          * @param  DataLen 待写入的数据字节数
          * @retval 写入用户自定义数据状态
          */
        [DllImport("USB2XXX.dll")]
        public static extern byte DEV_WriteUserData(Int32 DevHandle,Int32 OffsetAddr,byte[] pWriteData,Int32 DataLen);

        /**
          * @brief  从用户自定义数据区读出数据
          * @param  DevHandle 设备索引号
          * @param  OffsetAddr 数据写入偏移地址，起始地址为0x00，用户区总容量为0x10000字节，也就是64KBye
          * @param  pReadData 用户数据缓冲区首地址
          * @param  DataLen 待读出的数据字节数
          * @retval 读出用户自定义数据的状态
          */
        [DllImport("USB2XXX.dll")]
        public static extern byte DEV_ReadUserData(Int32 DevHandle,Int32 OffsetAddr,byte[] pReadData,Int32 DataLen);
        /**
          * @brief  设置可变电压输出引脚输出电压值
          * @param  DevHandle 设备索引号
          * @param  PowerLevel 输出电压值
          * @retval 设置输出电压状态
          */
        [DllImport("USB2XXX.dll")]
        public static extern bool DEV_SetPowerLevel(Int32 DevHandle,byte PowerLevel);
        /**
          * @brief  或者CAN或者LIN的时间戳原始值
          * @param  DevHandle 设备索引号
          * @param  pTimestamp 时间戳指针
          * @retval 获取时间戳状态
          */
        [DllImport("USB2XXX.dll")]
        public static extern bool  DEV_GetTimestamp(Int32 DevHandle,byte BusType,Int32[] pTimestamp);

        /**
          * @brief  复位CAN/LIN时间戳，需要在初始化CAN/LIN之后调用
          * @param  DevHandle 设备索引号
          * @retval 复位时间戳状态
          */
        [DllImport("USB2XXX.dll")]
        public static extern bool  DEV_ResetTimestamp(Int32 DevHandle);
        /**
          * @brief  获取dll编译日期
          * @param  pDateTime 输出DLL编译日期字符串
          * @retval 获取dll编译日期字符串
          */
        [DllImport("USB2XXX.dll")]
        public static extern bool DEV_GetDllBuildTime(StringBuilder pDateTime);
    }
}
