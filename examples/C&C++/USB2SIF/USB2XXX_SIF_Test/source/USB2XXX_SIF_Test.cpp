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
#include "usb2sif.h"
#if _WIN32
#include <windows.h>
#pragma comment(lib,"USB2XXX.lib")
#endif

#define GET_FIRMWARE_INFO       1//获取固件信息


int main(int argc, const char* argv[])
{
#if GET_FIRMWARE_INFO
    DEVICE_INFO DevInfo;
#endif
    int DevHandle[10];
    int SifMasterIndex = 0;
    int SifSlaveIndex = 1;
    int DevIndex = 0;
    bool state;
    int ret;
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
    //初始化配置SIF
    SIF_CONFIG SIFConfig;
    SIFConfig.Data0HighTimeUs = 500;
    SIFConfig.Data0LowTimeUs = 1000;
    SIFConfig.Data1HighTimeUs = 1000;
    SIFConfig.Data1LowTimeUs = 500;
    SIFConfig.SyncLowTimeUs = 15500;
    SIFConfig.SyncHighTimeUs = 500;
    SIFConfig.IdleLevel = 1;
    SIFConfig.MasterMode = SIF_MASTER;
    SIFConfig.VbatOut = 2;
    SIFConfig.MaxDLC = 14;
    SIFConfig.MsbFirst = 1;
    SIFConfig.CheckType = 1;
    ret = SIF_Init(DevHandle[DevIndex], SifMasterIndex, &SIFConfig);
    if (ret != SIF_SUCCESS) {
        printf("Config SIF failed!\n");
        return 0;
    }
    else {
        printf("Config SIF Success!\n");
    }
    SIFConfig.MasterMode = 0;
    ret = SIF_Init(DevHandle[DevIndex], SifSlaveIndex, &SIFConfig);
    if (ret != SIF_SUCCESS) {
        printf("Config SIF failed!\n");
        return 0;
    }
    else {
        printf("Config SIF Success!\n");
    }
    const int MsgLen = 5;
    SIF_MSG SIFMsg[MsgLen];
    //后面4个ID全部为主机发送数据模式
    for (int f = 0;f < MsgLen;f++) {
        SIFMsg[f].DataLen = 15;
        SIFMsg[f].Timestamp = 250;
        SIFMsg[f].TimestampHigh = 1;//当前帧发送次数
        for(int i=0;i<SIFMsg[f].DataLen;i++){
            SIFMsg[f].Data[i] = (f<<4)|i;//随便填充发送的数据
        }
    }
    ret = SIF_StartMsgTable(DevHandle[DevIndex], SifMasterIndex, SIFMsg, 5,0xFFFFFFFF);
    if (ret < SIF_SUCCESS) {
        printf("Send SIF msg failed!\n");
    }
    else {
        printf("Send SIF msg Success!\n");
    }
    for(int t=0;t<3;t++){
        Sleep(1000);
        SIF_MSG SIFOutMsg[MsgLen*3+100];
        ret = SIF_GetMsg(DevHandle[DevIndex],SifSlaveIndex,SIFOutMsg);
        for(int i=0;i<ret;i++){
            printf("Msg[%d][%06d]=",i,SIFOutMsg[i].Timestamp);
            for(int j=0;j<SIFOutMsg[i].DataLen;j++){
                printf("%02X ",SIFOutMsg[i].Data[j]);
            }
            printf("\n");
        }
    }
    ret = SIF_StopMsgTable(DevHandle[DevIndex], SifMasterIndex);
    if (ret != SIF_SUCCESS) {
        printf("Stop SIF Table failed!\n");
    }
    else {
        printf("Stop SIF Table Success!\n");
    }

    USB_CloseDevice(DevHandle[DevIndex]);
	return 0;
}

