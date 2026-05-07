using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;
using System.Linq;
using System.Diagnostics;
using System.Text;
using System.IO;
using USB2XXX;
using USB2XXX_EX;
/**
 * 注意：若运行程序提示找不到USB2XXX.dll文件，可以将工程目录下的所有dll文件拷贝到exe程序输出目录下即可（一般是./bin/Release或者./bin/Debug目录）
 */
namespace USB2XXX_LIN_Test
{
    class Program
    {
        //若出现USB断开连接，使用该函数进行重连设备
        public bool ReConnectDev(int TimeOut, int DevHandle, Byte LINIndex)
        {
            byte state;
            int ret;
            int TimeOutTemp=0;
            do{
                state = USB_DEVICE.USB_RetryConnect(DevHandle);
                if(state!=0){
                    break;
                }else{
                    System.Threading.Thread.Sleep(100);
                    TimeOutTemp += 100;
                }
            }while(TimeOutTemp < TimeOut);
                    //初始化配置LIN
#if LIN_MASTER_TEST
            ret = USB2LIN_EX.LIN_EX_Init(DevHandle, LINIndex, 19200, 1);//初始化为主机
#else
            ret = USB2LIN_EX.LIN_EX_Init(DevHandle, LINIndex, 19200, 0);//初始化为从机
#endif
            if (ret == USB2LIN_EX.LIN_EX_SUCCESS)
            {
                return true;
            }
            return false;
        }
        static void Main(string[] args)
        {
            USB_DEVICE.DEVICE_INFO DevInfo = new USB_DEVICE.DEVICE_INFO();
            Int32[] DevHandles = new Int32[20];
            Int32 DevHandle = 0;
            Byte LINIndex = 0;
            Byte state;
            Int32 DevNum, ret=0;
            String[] MSGTypeStr = new String[10]{"UN","MW","MR","SW","SR","BK","SY","ID","DT","CK"};
            String[] CKTypeStr = new String[5]{"STD","EXT","USER","NONE","ERROR"};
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
            //获取固件信息
            StringBuilder FuncStr = new StringBuilder(256);
            state = USB_DEVICE.DEV_GetDeviceInfo(DevHandle, ref DevInfo, FuncStr);
            if (state == 0)
            {
                Console.WriteLine("Get device infomation error!");
                return;
            }
            else
            {
                Console.WriteLine("Firmware Info:");
                Console.WriteLine("    Name:" + Encoding.Default.GetString(DevInfo.FirmwareName));
                Console.WriteLine("    Build Date:" + Encoding.Default.GetString(DevInfo.BuildDate));
                Console.WriteLine("    Firmware Version:v{0}.{1}.{2}", (DevInfo.FirmwareVersion >> 24) & 0xFF, (DevInfo.FirmwareVersion >> 16) & 0xFF, DevInfo.FirmwareVersion & 0xFFFF);
                Console.WriteLine("    Hardware Version:v{0}.{1}.{2}", (DevInfo.HardwareVersion >> 24) & 0xFF, (DevInfo.HardwareVersion >> 16) & 0xFF, DevInfo.HardwareVersion & 0xFFFF);
                Console.WriteLine("    Functions:" + DevInfo.Functions.ToString("X8"));
                Console.WriteLine("    Functions String:" + FuncStr);
            }
            //创建数据保存文件
            UInt64 logFileHandle = LIN_LOG_FILE.lin_open_file(new StringBuilder("lin_log_file.csv"),LIN_LOG_FILE.LFT_AUTO,LIN_LOG_FILE.FOM_WRITE_ONLY,LIN_LOG_FILE.TIME_FORMAT_SEC);
            if (logFileHandle == 0)
            {
                Console.WriteLine("Creat LIN log file failed!");
                return;
            }
            //初始化配置LIN
            ret = USB2LIN_EX.LIN_EX_Init(DevHandle, LINIndex, 19200, 0);//初始化为从机
            if (ret != USB2LIN_EX.LIN_EX_SUCCESS)
            {
                Console.WriteLine("Config LIN failed!");
                return;
            }
            else
            {
                Console.WriteLine("Config LIN Success!");
            }
            //循环获取接收到的数据，该操作可以用作LIN总线数据监控
            Console.WriteLine("Start Get LIN Data...");
            int RunTimeMs = 10000;//只运行10秒钟，10秒钟后结束数据监听，可自行修改
            while (RunTimeMs > 0)
            {
                USB2LIN_EX.LIN_EX_MSG[] LINMsg = new USB2LIN_EX.LIN_EX_MSG[1024];//缓冲区尽量大一点，防止益处
                //将数组转换成指针
                IntPtr pt = Marshal.AllocHGlobal(Marshal.SizeOf(typeof(USB2LIN_EX.LIN_EX_MSG)) * LINMsg.Length);

                ret = USB2LIN_EX.LIN_EX_SlaveGetData(DevHandle, LINIndex, pt);
                for(int i=0;i<ret;i++){
                    LINMsg[i] = (USB2LIN_EX.LIN_EX_MSG)Marshal.PtrToStructure((IntPtr)(pt + i * Marshal.SizeOf(typeof(USB2LIN_EX.LIN_EX_MSG))), typeof(USB2LIN_EX.LIN_EX_MSG));
                    Console.WriteLine("{0} SYNC[{1:X2}] PID[{2:X2}] ", MSGTypeStr[LINMsg[i].MsgType], LINMsg[i].Sync, LINMsg[i].PID);
                    for(int j=0;j<LINMsg[i].DataLen;j++){
                        Console.Write("{0:X2} ", LINMsg[i].Data[j]);
                    }
                    Console.WriteLine("[{0}][{1:X2}] [{2}]:{3}]:{4}].{5}]]\n", CKTypeStr[LINMsg[i].CheckType], LINMsg[i].Check, (LINMsg[i].Timestamp / 36000000) % 60, (LINMsg[i].Timestamp / 600000) % 60, (LINMsg[i].Timestamp / 10000) % 60, (LINMsg[i].Timestamp / 10) % 1000);
                }
                LIN_LOG_FILE.lin_save_msg(logFileHandle, LINMsg,ret);
                //释放内存
                Marshal.FreeHGlobal(pt);
                System.Threading.Thread.Sleep(10);
                RunTimeMs -= 10;
            }
            LIN_LOG_FILE.lin_close_file(logFileHandle);
            Console.WriteLine("Close Device!");
            //关闭设备
            USB_DEVICE.USB_CloseDevice(DevHandle);
            return;
        }
    }
}
