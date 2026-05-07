using System;

using System.Collections.Generic;

using System.Linq;

using System.Text;

using System.Runtime.InteropServices;
using USB2XXX;


namespace USB2XXX_EX{
    class LIN_LOG_FILE
    {
        /**
         *@name 文件记录类型
         *@brief LIN数据记录文件类型宏定义
         *@{
        */
        public const Int32 LFT_AUTO      =  0;  ///<根据文件后缀名自动识别文件类型
        public const Int32 LFT_TEXT      =  1;  ///<以txt文件后缀方式记录
        public const Int32 LFT_CSV       =  2;  ///<表格文件格式
        public const Int32 LFT_ASC       =  3;  ///<asc文件格式
        public const Int32 LFT_BLF       =  4;  ///<blf文件格式
        public const Int32 LFT_RAW       =  5;  ///<原始数据文件格式
        /** @} */

        /**
         *@name 文件打开方式
         *@brief 创建文件时指定文件打开方式
         *@{
        */
        public const Int32 FOM_NOT_OPEN  = 0x0000;   ///<保留未用
        public const Int32 FOM_READ_ONLY = 0x0001;   ///<只读模式打开，一般读数据的时候使用该模式
        public const Int32 FOM_WRITE_ONLY= 0x0002;   ///<写模式打开，一般记录数据到文件的时候使用该模式
        public const Int32 FOM_READ_WRITE= 0x0003;   ///<写读模式打开，一般用于添加数据到文件的时候使用该模式
        /** @} */

        /**
         *@name 时间格式
         *@brief 指定文件记录数据时的文件格式，文件格式为LFT_TEXT，LFT_CSV时才有用
         *@{
        */
        public const Int32 TIME_FORMAT_OFFSET = 0x00;   ///<按照"hh:mm.ss.zzz"时间格式记录，时间是设备上电时候开始计时
        public const Int32 TIME_FORMAT_INCREMENT = 0x01;   ///<按照当前帧跟前一帧的时间差，单位为秒
        public const Int32 TIME_FORMAT_SYSTEM = 0x02;   ///<按照"hh:mm.ss.zzz"时间格式记录，时间是当前系统时间
        public const Int32 TIME_FORMAT_SEC = 0x03;   ///<按照当前帧跟第一帧的时间差记录时间，单位为秒
        /** @} */

        /**
         * @brief  打开创建数据文件，在读取或者记录文件前必须调用
         * @param  pFileName 文件路径字符串
         * @param  FileType 文件类型
         * @param  OpenMode 文件打开方式
         * @param  TimeFormat 时间格式
         * @return 文件句柄
         * @retval 0 文件创建失败
         * @retval <0 函数调用失败
         */
        [DllImport("USB2XXX_EX.dll")]
        public static extern UInt64 lin_open_file(StringBuilder pFileName,int FileType,int OpenMode,int TimeFormat);
        /**
         * @brief  将LIN消息记录到文件
         * @param  pHandleFile 文件具备，通过调用 @lin_open_file 函数获取
         * @param  pMsg LIN消息数组
         * @param  MsgNum 需要记录的消息帧数
         * @return 函数执行状态
         * @retval 0 函数调用成功
         * @retval <0 函数调用失败
         */
        [DllImport("USB2XXX_EX.dll")]
        public static extern Int32 lin_save_msg(UInt64 pHandleFile, USB2LIN_EX.LIN_EX_MSG[] pMsg, int MsgNum);

        /**
         * @brief  从文件读取LIN消息
         * @param  pHandleFile 文件具备，通过调用 @lin_open_file 函数获取
         * @param  MsgIndex 开始读取帧的起始偏移位置
         * @param  pMsg LIN消息数组
         * @param  MsgNum 需要读取的消息帧数
         * @return 实际读到的LIN消息帧数
         * @retval <0 函数调用失败
         */
        [DllImport("USB2XXX_EX.dll")]
        public static extern Int32 lin_read_msg(UInt64 pHandleFile,int MsgIndex, IntPtr pMsg,int MsgNum);

        /**
         * @brief  获取当前文件已经记录的LIN消息帧数
         * @param  pHandleFile 文件具备，通过调用 @lin_open_file 函数获取
         * @return 当前文件记录的数据帧数
         */
        [DllImport("USB2XXX_EX.dll")]
        public static extern Int32 lin_get_msg_num(UInt64 pHandleFile);

        /**
         * @brief  关闭数据记录文件，结束文件记录
         * @param  pHandleFile 文件具备，通过调用 @lin_open_file 函数获取
         * @return 函数执行状态
         * @retval 0 函数调用成功
         * @retval <0 函数调用失败
         */
        [DllImport("USB2XXX_EX.dll")]
        public static extern Int32 lin_close_file(UInt64 pHandleFile);
    }

}
