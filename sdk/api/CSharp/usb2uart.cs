using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using System.Runtime.InteropServices;

namespace USB2XXX
{
    class USB2UART
    {
        //定义函数返回错误代码
        public const Int32 UART_SUCCESS = (0);              //函数执行成功
        public const Int32 UART_ERR_NOT_SUPPORT = (-1);     //适配器不支持该函数
        public const Int32 UART_ERR_USB_WRITE_FAIL = (-2);  //USB写数据失败
        public const Int32 UART_ERR_USB_READ_FAIL = (-3);   //USB读数据失败
        public const Int32 UART_ERR_CMD_FAIL = (-4);        //命令执行失败
        //数据位宽
        public const Byte UART_WORD_LENGTH_8BIT   = 0;
        public const Byte UART_WORD_LENGTH_9BIT   = 1;
        //停止位
        public const Byte UART_STOP_BITS_1        = 0;
        public const Byte UART_STOP_BITS_05       = 1;
        public const Byte UART_STOP_BITS_2        = 2;
        public const Byte UART_STOP_BITS_15       = 3;
        //奇偶校验位
        public const Byte UART_PARITY_NO          = 0;
        public const Byte UART_PARITY_EVEN        = 4;
        public const Byte UART_PARITY_ODD         = 6;
        //TE控制信号输出
        public const Byte UART_TE_DISEN           = 0x00;
        public const Byte UART_TE_EN_LOW          = 0x80;
        public const Byte UART_TE_EN_HIGH         = 0x81;
        //内部上拉电阻控制
        public const Byte UART_PPR_DISABLE        =  0x40;
        public const Byte UART_PPR_ENABLE         =  0x42;
        //定义初始化UART初始化数据类型
        public struct UART_CONFIG
        {
            public UInt32 BaudRate;  //波特率
            public Byte WordLength;   //数据位宽，0-8bit,1-9bit
            public Byte StopBits;     //停止位宽，0-1bit,1-0.5bit,2-2bit,3-1.5bit
            public Byte Parity;       //奇偶校验，0-No,4-Even,6-Odd
            public Byte TEPolarity;   ///<TE输出控制，0x80-输出TE信号，且低电平有效，0x81-输出TE信号，且高电平有效，0x00不输出TE信号，0x42-使能LIN总线上的上拉电阻，0x40-关闭LIN总线上的上拉电阻，0x24-将当前串口跟SENT增强模块连接
        }
        /**
         * @brief  初始化UART，必须调用，否则后面的函数无法正常执行
         * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
         * @param  Channel UART通道号，从0开始编号
         * @param  pConfig 初始化结构体指针
         * @return 函数执行状态
         * @retval =0 函数执行成功
         * @retval <0 函数调用失败
         */
        [DllImport("USB2XXX.dll")]
        public static extern Int32 UART_Init(Int32 DevHandle, Byte Channel, ref UART_CONFIG pConfig);

        /**
         * @brief  发送UART数据，该函数为阻塞函数，数据发送完毕后函数才会返回
         * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
         * @param  Channel UART通道号，从0开始编号
         * @param  pWriteData 待发送的数据字节数组指针
         * @param  DataSize 待发送的数据字节数
         * @return 函数执行状态
         * @retval =0 函数执行成功
         * @retval <0 函数调用失败
         */
        [DllImport("USB2XXX.dll")]
        public static extern Int32 UART_WriteBytes(Int32 DevHandle,Byte Channel,Byte[] pWriteData,Int32 DataSize);

        /**
         * @brief  发送UART数据，发送数据前会发送同步间隔信号，该函数为阻塞函数，数据发送完毕后函数才会返回
         * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
         * @param  Channel UART通道号，从0开始编号
         * @param  BreakLen 同步间隔宽度，0-不发送，10~26-发送指定位宽同步间隔
         * @param  pWriteData 待发送的数据字节数组指针
         * @param  DataSize 待发送的数据字节数
         * @return 函数执行状态
         * @retval =0 函数执行成功
         * @retval <0 函数调用失败
         */
        [DllImport("USB2XXX.dll")]
        public static extern Int32 UART_WriteBytesWithBreak(Int32 DevHandle, Byte Channel, Byte BreakLen, Byte[] pWriteData, Int32 DataSize);

        /**
         * @brief  发送UART数据，该函数为非阻塞函数，调用后数据会先缓存到适配器，然后立即返回，适配器继续发送数据
         * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
         * @param  Channel UART通道号，从0开始编号
         * @param  pWriteData 待发送的数据字节数组指针
         * @param  DataSize 待发送的数据字节数
         * @return 函数执行状态
         * @retval =0 函数执行成功
         * @retval <0 函数调用失败
         */
        [DllImport("USB2XXX.dll")]
        public static extern Int32 UART_WriteBytesAsync(Int32 DevHandle,Byte Channel,Byte[] pWriteData,Int32 DataSize);

        /**
         * @brief  发送UART数据，发送数据前会先发送同步间隔信号，该函数为非阻塞函数，调用后数据会先缓存到适配器，然后立即返回，适配器继续发送数据
         * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
         * @param  Channel UART通道号，从0开始编号
         * @param  BreakLen 同步间隔宽度，0-不发送，10~26-发送指定位宽同步间隔
         * @param  pWriteData 待发送的数据字节数组指针
         * @param  DataSize 待发送的数据字节数
         * @return 函数执行状态
         * @retval =0 函数执行成功
         * @retval <0 函数调用失败
         */
        [DllImport("USB2XXX.dll")]
        public static extern Int32 UART_WriteBytesAsyncWithBreak(Int32 DevHandle, Byte Channel, Byte BreakLen, Byte[] pWriteData, Int32 DataSize);

        /**
         * @brief  发送读取UART数据，发送完数据后会按照设定读取指定字节数数据，除非超时为止
         * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
         * @param  Channel UART通道号，从0开始编号
         * @param  BreakLen 同步间隔宽度，0-不发送，10~26-发送指定位宽同步间隔
         * @param  pWriteData 待发送的数据字节数组指针
         * @param  WriteSize 待发送的数据字节数
         * @param  pReadData 存储读取数据的字节数组指针
         * @param  ReadSize 待读取的数据字节数
         * @param  TimeOutMs 等待读取数据的超时时间，单位为毫秒
         * @return 函数执行状态
         * @retval >=0 函数执行成功,大于0表示实际读到的有效数据字节数
         * @retval <0 函数调用失败
         */
        [DllImport("USB2XXX.dll")]
        public static extern Int32 UART_WriteReadBytesWithBreak(Int32 DevHandle, Byte Channel, Byte BreakLen, Byte[] pWriteData, Int32 WriteSize, Byte[] pReadData, Int32 ReadSize, Int32 TimeOutMs);

        /**
         * @brief  根据设定的字节间隔发送数据，该函数为阻塞函数，数据发送完毕后才会返回
         * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
         * @param  Channel UART通道号，从0开始编号
         * @param  pWriteData 待发送的数据字节数组指针
         * @param  DataSize 待发送的数据字节数
         * @param  IntervalTimeMs 发送数据间隔时间，单位为毫秒
         * @return 函数执行状态
         * @retval =0 函数执行成功
         * @retval <0 函数调用失败
         */
        [DllImport("USB2XXX.dll")]
        public static extern Int32 UART_WriteBytesInterval(Int32 DevHandle,Byte Channel,Byte[] pWriteData,Int32 DataSize,Byte IntervalTimeMs);

        /**
         * @brief  根据设定的字节间隔发送数据，该函数为阻塞函数，数据发送完毕后才会返回
         * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
         * @param  Channel UART通道号，从0开始编号
         * @param  pWriteData 待发送的数据字节数组指针
         * @param  DataSize 待发送的数据字节数
         * @param  IntervalTimeUs 发送数据间隔时间，单位为微秒
         * @return 函数执行状态
         * @retval =0 函数执行成功
         * @retval <0 函数调用失败
         */
        [DllImport("USB2XXX.dll")]
        public static extern Int32 UART_WriteBytesIntervalUs(Int32 DevHandle, Byte Channel, Byte[] pWriteData, Int32 DataSize, Byte IntervalTimeUs);

        /**
         * @brief  获取适配器已经接收到的串口数据
         * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
         * @param  Channel UART通道号，从0开始编号
         * @param  pReadData 待存储数据的数据缓冲区，注意缓冲区大小设置，太小了可能会到之后缓冲区溢出，程序崩溃
         * @param  TimeOutMs 等待数据超时时间，超时时间内若读取到数据则立即返回，否则等到超时时间到之后才返回
         * @return 函数执行状态
         * @retval >=0 成功读到的数据字节数
         * @retval <0 函数调用失败
         */
        [DllImport("USB2XXX.dll")]
        public static extern Int32 UART_ReadBytes(Int32 DevHandle,Byte Channel,Byte[] pReadData,Int32 TimeOutMs);

        /**
         * @brief  清空数据接收缓冲区数据
         * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
         * @param  Channel UART通道号，从0开始编号
         * @return 函数执行状态
         * @retval =0 函数执行成功
         * @retval <0 函数调用失败
         */
        [DllImport("USB2XXX.dll")]
        public static extern Int32 UART_ClearData(Int32 DevHandle,Byte Channel);
    }
}
