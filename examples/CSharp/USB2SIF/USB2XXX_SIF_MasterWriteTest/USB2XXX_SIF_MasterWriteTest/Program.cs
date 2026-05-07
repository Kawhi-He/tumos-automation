using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;
using System.Linq;
using System.Diagnostics;
using System.Text;
using System.IO;
using USB2XXX;

namespace USB2XXX_SIF_MasterWriteTest
{
    class Program
    {
        static void Main(string[] args)
        {
            USB_DEVICE.DEVICE_INFO DevInfo = new USB_DEVICE.DEVICE_INFO();
            Int32[] DevHandles = new Int32[20];
            Int32 DevHandle = 0;
            Byte SIFIndex = 0;
            Byte state;
            Int32 DevNum, ret = 0;
            string dllFilePath = "USB2XXX.dll";
            if (!File.Exists(dllFilePath))
            {
                Console.WriteLine("请先将USB2XXX.dll和libusb-1.0.dll文件复制到exe程序文件输出目录下!");
                Console.WriteLine("dll文件在‘usb2can_lin_pwm_example/sdk/libs/windows’目录下！");
                Console.WriteLine("程序是32位的就复制‘x86’目录下文件，程序是64位的就复制‘x86_64’目录下文件！");
                return;
            }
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
            DevHandle = DevHandles[0];//选择使用第一个设备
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
            //获取固件信息
            StringBuilder FuncStr = new StringBuilder(256);
            state = USB_DEVICE.DEV_GetDeviceInfo(DevHandle, ref DevInfo, FuncStr);
            if (state==0)
            {
                Console.WriteLine("Get device infomation error!");
                return;
            }
            else
            {
                Console.WriteLine("Firmware Info:");
                Console.WriteLine("    DevHandle:" + DevHandle.ToString("X8"));
                Console.WriteLine("    Name:" + Encoding.Default.GetString(DevInfo.FirmwareName));
                Console.WriteLine("    Build Date:" + Encoding.Default.GetString(DevInfo.BuildDate));
                Console.WriteLine("    Firmware Version:v{0}.{1}.{2}", (DevInfo.FirmwareVersion >> 24) & 0xFF, (DevInfo.FirmwareVersion >> 16) & 0xFF, DevInfo.FirmwareVersion & 0xFFFF);
                Console.WriteLine("    Hardware Version:v{0}.{1}.{2}", (DevInfo.HardwareVersion >> 24) & 0xFF, (DevInfo.HardwareVersion >> 16) & 0xFF, DevInfo.HardwareVersion & 0xFFFF);
                Console.WriteLine("    Functions:" + DevInfo.Functions.ToString("X8"));
                Console.WriteLine("    Functions String:" + FuncStr);
            }
            //初始化配置SIF
            USB2SIF.SIF_CONFIG SIFConfig;
            SIFConfig.Data0HighTimeUs = 500;
            SIFConfig.Data0LowTimeUs = 1000;
            SIFConfig.Data1HighTimeUs = 1000;
            SIFConfig.Data1LowTimeUs = 500;
            SIFConfig.SyncLowTimeUs = 15500;
            SIFConfig.SyncHighTimeUs = 500;
            SIFConfig.IdleLevel = 1;
            SIFConfig.MasterMode = USB2SIF.SIF_MASTER;
            SIFConfig.VbatOut = 2;
            SIFConfig.MaxDLC = 14;
            SIFConfig.MsbFirst = 1;
            SIFConfig.CheckType = 1;
            ret = USB2SIF.SIF_Init(DevHandle, SIFIndex, ref SIFConfig);
            if (ret != USB2SIF.SIF_SUCCESS)
            {
                Console.WriteLine("Init Device error!");
                return;
            }
            //发送数据
            USB2SIF.SIF_MSG[] SifMsg = new USB2SIF.SIF_MSG[5];
            for (int i = 0; i < SifMsg.Length; i++)
            {
                byte[] TestData = new byte[]{0x08,0x61,0x00,0x22,0x01,0x40,0x19,0x01,0x5E,0xDA,0x02,0x00,0x02,0x92};
                SifMsg[i].Data = new byte[20];//必须分配20字节空间，否则出错
                for (int j = 0; j < TestData.Length; j++)
                {
                    SifMsg[i].Data[j] = TestData[j];
                }
                SifMsg[i].DataLen = (byte)TestData.Length;
                SifMsg[i].Flags = 0;
                SifMsg[i].Timestamp = 0;
                SifMsg[i].TimestampHigh = 0;
            }
            ret = USB2SIF.SIF_SendMsg(DevHandle, SIFIndex, SifMsg, (UInt32)SifMsg.Length);
            if (ret != USB2SIF.SIF_SUCCESS)
            {
                Console.WriteLine("Send Data Error!ret={1}",ret);
                return;
            }
            else
            {
                Console.WriteLine("Send Data Success!");
            }
            Console.WriteLine("Test End!");
        }
    }
}
