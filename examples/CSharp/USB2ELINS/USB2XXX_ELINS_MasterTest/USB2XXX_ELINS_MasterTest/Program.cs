using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;
using System.Linq;
using System.Diagnostics;
using System.Text;
using System.IO;
using USB2XXX;

namespace USB2XXX_ELINS_MasterTest
{
    class Program
    {
        static void Main(string[] args)
        {
            Int32[] DevHandles = new Int32[20];
            Int32 DevHandle = 0;
            Byte Ch = 0;
            byte state;
            Int32 DevNum, ret = 0;
            //扫描查找设备
            DevNum = USB_DEVICE.USB_ScanDevice(DevHandles);
            if (DevNum <= 0)
            {
                Console.WriteLine("No device connected!");
                return;
            }
            else
            {
                Console.WriteLine("Have {0} device connected!", DevNum);
            }
            //从设备数组里面获取当前设备的设备号
            DevHandle = DevHandles[0];
            //打开设备
            state = USB_DEVICE.USB_OpenDevice(DevHandle);
            if (state==0)
            {
                Console.WriteLine("Open device error!");
                return;
            }
            else
            {
                Console.WriteLine("Open device success!");
            }
            //初始化配置LIN
            ret = USB2ELINS.ELINS_Init(DevHandle, Ch, 500000, 1,1,1);//初始化为主机
            if (ret != USB2ELINS.ELINS_SUCCESS)
            {
                Console.WriteLine("Config ELINS failed!");
                return;
            }
            else
            {
                Console.WriteLine("Config ELINS Success!");
            }
            /************************************主机写数据************************************/
            uint MsgIndex = 0;
            USB2ELINS.ELINS_MSG[] Msg = new USB2ELINS.ELINS_MSG[2];
            //添加第一帧数据，发送数据
            Msg[MsgIndex].BreakBits = 13;
            Msg[MsgIndex].ACKValue = new Byte[4];
            Msg[MsgIndex].Data = new Byte[64];
            Msg[MsgIndex].SYNC = 0x55;
            Msg[MsgIndex].CmdCode = USB2ELINS.ELINS_CMD_BW;//广播写，数据域长度为12字节
            Msg[MsgIndex].DevID = 0;
            Msg[MsgIndex].RegAddr = 0;
            Msg[MsgIndex].DataLen = 64;
            for (int i = 0; i < Msg[MsgIndex].DataLen; i++)
            {
                Msg[MsgIndex].Data[i] = (byte)i;
            }
            Msg[MsgIndex].MsgSendTimes = 1;//当前帧只发送一次
            Msg[MsgIndex].TimeStamp = 1000;//跟下一帧间隔为1000us
            MsgIndex++;
            //添加第二帧读数据帧
            Msg[MsgIndex].BreakBits = 13;
            Msg[MsgIndex].ACKValue = new Byte[4];
            Msg[MsgIndex].Data = new Byte[64];
            Msg[MsgIndex].SYNC = 0x55;
            Msg[MsgIndex].CmdCode = USB2ELINS.ELINS_CMD_SDR;//Single Device Read
            Msg[MsgIndex].DevID = 0;
            Msg[MsgIndex].RegAddr = 1;
            Msg[MsgIndex].DataLen = 12;//需要读12字节数据
            Msg[MsgIndex].MsgSendTimes = 1;//当前帧只发送一次
            Msg[MsgIndex].TimeStamp = 1000;//跟下一帧间隔为1000us
            MsgIndex++;
            /********************需要发送更多帧数据，请按照前面的方式继续添加********************/
            //设置调度表发送次数
            ret = USB2ELINS.ELINS_MasterStartSch(DevHandle, Ch, Msg, 1,1,1);//次数为0xFFFFFFFF表示一直发送数据
            if (ret < USB2ELINS.ELINS_SUCCESS)
            {
                Console.WriteLine("Master Start Sch failed!");
                return;
            }
            else
            {
                Console.WriteLine("Master Start Sch success!");
            }
            System.Threading.Thread.Sleep(100);
            //读取调度表发送出去的数据
            //分配存储返回数据空间，尽量分配大一点，防止缓冲区溢出出错
            IntPtr pt = Marshal.AllocHGlobal(Marshal.SizeOf(typeof(USB2ELINS.ELINS_MSG)) * 100);
            for (int t = 0; t < 10; t++)
            {
                ret = USB2ELINS.ELINS_GetMsg(DevHandle, Ch, pt,100);
                if (ret < USB2ELINS.ELINS_SUCCESS)
                {
                    Console.WriteLine("Get ELINS Data failed!");
                    //释放内存
                    Marshal.FreeHGlobal(pt);
                    return;
                }
                else
                {
                    //显示主机调度表模式发送出去的数据
                    Console.WriteLine("MsgLen = {0}", ret);
                    for (int i = 0; i < ret; i++)
                    {
                        USB2ELINS.ELINS_MSG OutMsg = (USB2ELINS.ELINS_MSG)Marshal.PtrToStructure((IntPtr)(pt + i * Marshal.SizeOf(typeof(USB2ELINS.ELINS_MSG))), typeof(USB2ELINS.ELINS_MSG));
                        Console.Write("CmdCode[{0:X2}] DevID[{1:X2}] RegAddr[{2:X4}] DataLen[{3}] CRC[{4:X4}]Data=", OutMsg.CmdCode, OutMsg.DevID, OutMsg.RegAddr, OutMsg.DataLen, OutMsg.Crc16);
                        for (int j = 0; j < OutMsg.DataLen; j++)
                        {
                            Console.Write("{0:X2} ", OutMsg.Data[j]);
                        }
                        Console.WriteLine("");
                    }
                }
                System.Threading.Thread.Sleep(100);
            }
            //停止调度表发送数据
            USB2ELINS.ELINS_MasterStopSch(DevHandle, Ch);
            //释放内存
            Marshal.FreeHGlobal(pt);
            USB_DEVICE.USB_CloseDevice(DevHandle);
        }
    }
}
