/**
 * @file   USB2XXX_LINEX_Test.cpp
 * @brief  LIN数据收发相关测试
 * @author wdluo(wdluo@toomoss.com)
 * @version 1.0
 * @date 2022-12-03
 * @copyright Copyright (c) 2022 重庆图莫斯电子科技有限公司
 */
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include "usb_device.h"
#include "usb2lin_ex.h"
#if _WIN32
#include <windows.h>
#pragma comment(lib,"USB2XXX.lib")
#endif

#define GET_FIRMWARE_INFO       1//获取固件信息


//检测到USB断开之后重连设备
void RetryConnect(int DevHandle, int Channel)
{
    static int retry = 0;
    int n = 0;
    do {
        if (USB_RetryConnect(DevHandle)) {
            int ret = LIN_EX_Init(DevHandle, Channel,19200,1);
            if (ret == LIN_EX_SUCCESS) {
                retry++;
                printf("重连成功次数：%d\n", retry);
                return;
            }
            return;
        }
#if _WIN32
        Sleep(100);
#else
        usleep(100*1000);
#endif
        n++;
    } while (n<100);
    printf("重连失败！！\n");
}

int main(int argc, const char* argv[])
{
#if GET_FIRMWARE_INFO
    DEVICE_INFO DevInfo;
#endif
    int DevHandle[10];
    int LINSlaveIndex = 0;
    int DevIndex = 0;
    bool state;
    int ret;
    char *MSGTypeStr[]={"UN","MW","MR","SW","SR","BK","SY","ID","DT","CK"};
    char *CKTypeStr[]={"STD","EXT","USER","NONE","ERROR"};
    char t[64];
    DEV_GetDllBuildTime(t);
    printf("dll build time = %s\n",t);
    //扫描查找设备，并获取设备号
    ret = USB_ScanDevice(DevHandle);
    if (ret <= 0) {
        printf("No device connected!\n");
        return 0;
    }       
    else {
        printf("have %d device connected!\n", ret);
    }
    //打开设备
    state = USB_OpenDevice(DevHandle[DevIndex]);
    if (!state) {
        printf("Open device error!\n");
        return 0;
    }
#if GET_FIRMWARE_INFO
    char FunctionStr[256] = { 0 };
    //获取固件信息
    state = DEV_GetDeviceInfo(DevHandle[DevIndex], &DevInfo, FunctionStr);
    if (!state) {
        printf("Get device infomation error!\n");
        return 0;
    }
    else {
        printf("Firmware Info:\n");
        printf("Firmware Name:%s\n", DevInfo.FirmwareName);
        printf("Firmware Build Date:%s\n", DevInfo.BuildDate);
        printf("Firmware Version:v%d.%d.%d\n", (DevInfo.FirmwareVersion >> 24) & 0xFF, (DevInfo.FirmwareVersion >> 16) & 0xFF, DevInfo.FirmwareVersion & 0xFFFF);
        printf("Hardware Version:v%d.%d.%d\n", (DevInfo.HardwareVersion >> 24) & 0xFF, (DevInfo.HardwareVersion >> 16) & 0xFF, DevInfo.HardwareVersion & 0xFFFF);
        printf("Firmware SerialNumber:%08X%08X%08X\n", DevInfo.SerialNumber[0], DevInfo.SerialNumber[1], DevInfo.SerialNumber[2]);
    }
#endif

    //初始化配置LIN
    ret = LIN_EX_Init(DevHandle[DevIndex], LINSlaveIndex, 19200, LIN_EX_SLAVE);
    if (ret != LIN_EX_SUCCESS) {
        printf("Config LIN failed!\n");
        return 0;
    }
    else {
        printf("Config LIN Success!\n");
    }
   printf("Start Get LIN Data...\n");
    //循环获取接收到的数据，该操作可以用作LIN总线数据监控
   int d=1;
    for(int t=0;t<1000000;t++)
    {
        LIN_EX_MSG LINMsg[512];//缓冲区尽量大一点，防止益处
        int ret = LIN_EX_SlaveGetData(DevHandle[DevIndex],LINSlaveIndex,LINMsg);
        for(int i=0;i<ret;i++){
            printf("%s SYNC[%02X] PID[%02X] ",MSGTypeStr[LINMsg[i].MsgType],LINMsg[i].Sync,LINMsg[i].PID);
            for(int j=0;j<LINMsg[i].DataLen;j++){
                printf("%02X ",LINMsg[i].Data[j]);
            }
            printf("[%s][%02X] [%02d:%02d:%02d.%03d]\n",CKTypeStr[LINMsg[i].CheckType],LINMsg[i].Check,(LINMsg[i].Timestamp/36000000)%60,(LINMsg[i].Timestamp/600000)%60,(LINMsg[i].Timestamp/10000)%60,(LINMsg[i].Timestamp/10)%1000);
        }
        if(ret>0){
            if(((LINMsg[0].PID&0x3F)==0x3C)&&(LINMsg[0].Data[0]==2)){
                uint8_t data_buf[]={0x01,0x02,0x03,0x04,0x05,0x06,0x07,0x08,0x09,0x0A,0x0b,0x0c,0x0d,0x0e,0x0f,0x10};
                data_buf[0]=d++;
                LIN_EX_SetSlaveRespData(DevHandle[DevIndex],LINSlaveIndex,0x3D,data_buf,sizeof(data_buf),0,1);
            }else if(((LINMsg[0].PID&0x3F)==0x3C)&&(LINMsg[0].Data[0]==1)){
                uint8_t data_buf[]={0x11,0x00,0x33,0x44,0x55,0x66,0x77,0x88};
                data_buf[1]=d++;
                LIN_EX_SetSlaveRespData(DevHandle[DevIndex],LINSlaveIndex,0x3D,data_buf,sizeof(data_buf),0,1);
            }
        }
#if _WIN32
        //Sleep(1);
#else
        usleep(1*1000);
#endif
    }
    USB_CloseDevice(DevHandle[DevIndex]);
	return 0;
}
