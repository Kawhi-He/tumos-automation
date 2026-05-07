  /*
  ******************************************************************************
  * @file     : USB2XXX_MeLiBu_MasterTest.cpp
  * @Copyright: toomoss 
  * @Revision : ver 1.0
  * @Date     : 2021/7/19 9:33
  * @brief    : USB2XXX SENT test demo
  ******************************************************************************
  * @attention
  *
  * Copyright 2009-2014, toomoss.com
  * http://www.toomoss.com/
  * All Rights Reserved
  * 
  ******************************************************************************
  */
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include <windows.h>
#include "usb_device.h"
#include "usb2melibu.h"

int main(int argc, const char* argv[])
{
#if GET_FIRMWARE_INFO
    DEVICE_INFO DevInfo;
#endif
    int DevHandles[10];
    int SlaveHandle=1;
    int MasterHandle=0;
    int Channel = 0;//0-CAN1输出,1-CAN2输出
    bool state;
    int ret;
    //扫描查找设备
    ret = USB_ScanDevice(DevHandles);
    if (ret <= 0) {
        printf("No device connected!\n");
        return 0;
    }
    //打开设备
    state = USB_OpenDevice(DevHandles[SlaveHandle]);
    if (!state) {
        printf("Open device error!\n");
        return 0;
    }
    state = USB_OpenDevice(DevHandles[MasterHandle]);
    if (!state) {
        printf("Open device error!\n");
        return 0;
    }
#if GET_FIRMWARE_INFO
    char FunctionStr[256] = { 0 };
    //获取固件信息
    state = DEV_GetDeviceInfo(DevHandle[HandleIndex], &DevInfo, FunctionStr);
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
        printf("Firmware Functions:%s\n", FunctionStr);
    }
#endif
    //初始化配置ELINS
    ret = MeLiBu_Init(DevHandles[SlaveHandle], Channel,200000,0,1);
    if (ret != MELIBU_SUCCESS) {
        printf("Config ELINS failed!\n");
        return 0;
    }
    else {
        printf("Config ELINS Success!\n");
    }
    ret = MeLiBu_Init(DevHandles[MasterHandle], Channel,200000,1,1);
    if (ret != MELIBU_SUCCESS) {
        printf("Config ELINS failed!\n");
        return 0;
    }
    else {
        printf("Config ELINS Success!\n");
    }
    //Enhanced serial message format with 12-bit data field and 8-bit message id
    //Enhanced serial message format with 16-bit data field and 4-bit message id
    MELIBU_MSG ElinsMsg[2];
    for (int i = 0;i < 2;i++) {
        ElinsMsg[i].TimeStamp = 5000;//帧间隔时间
        ElinsMsg[i].ID = MeLiBu_GetID(4,0,0,0x2B);
        ElinsMsg[i].BreakBits = 13;
        ElinsMsg[i].DataLen = 12;
        ElinsMsg[i].MsgSendTimes = 1;
        for(int j=0;j<ElinsMsg[i].DataLen;j++){
            ElinsMsg[i].Data[j] = j+1;
            if(j>=9){
                ElinsMsg[i].Data[j] = 0x10+(j-9);
            }
        }
    }
    ret = MeLiBu_MasterStartSch(DevHandles[MasterHandle], Channel, ElinsMsg, 2, 100,0);
    if (ret != MELIBU_SUCCESS) {
        printf("Start ELINS failed!\n");
        return 0;
    }
    else {
        printf("Start ELINS Success!\n");
    } 
    int AllMasterMsgNum = 0;
    int AllSlaveMsgNum = 0;
    //接收发送出去的数据
    for (int t = 0;t < 50;t++) {
        Sleep(50);
        MELIBU_MSG msg[1000];
        ret = MeLiBu_GetMsg(DevHandles[SlaveHandle], Channel, msg,1000);
        for (int i = 0;i < ret;i++) {
            uint64_t tus = (uint64_t)(((uint64_t)msg[i].TimeStampHigh<<32)|msg[i].TimeStamp)*10;
            printf("[RX][%.6f][%04X-%02X]:",tus/1000000.0, msg[i].ID,msg[i].Status);
            uint8_t dlc = msg[i].DataLen;
            for (int j = 0;j < dlc;j++) {
                printf(" %02X", msg[i].Data[j]);
            }
            printf(" CRC16-%04X\n", msg[i].Crc16);
        }
        if(ret > 0){
            AllSlaveMsgNum += ret;
        }
        ret = MeLiBu_GetMsg(DevHandles[MasterHandle], Channel, msg,1000);
        for (int i = 0;i < ret;i++) {
            uint64_t tus = (uint64_t)(((uint64_t)msg[i].TimeStampHigh<<32)|msg[i].TimeStamp)*10;
            printf("[TX][%.6f][%04X-%02X]:",tus/1000000.0, msg[i].ID,msg[i].Status);
            uint8_t dlc = msg[i].DataLen;
            for (int j = 0;j < dlc;j++) {
                printf(" %02X", msg[i].Data[j]);
            }
            printf(" CRC16-%04X\n", msg[i].Crc16);
        }
        if(ret > 0){
            AllMasterMsgNum += ret;
        }
    }
    printf("AllMasterMsgNum=%d\n",AllMasterMsgNum);
    printf("AllSlaveMsgNum=%d\n",AllSlaveMsgNum);
    MeLiBu_Stop(DevHandles[MasterHandle], Channel);
    MeLiBu_Stop(DevHandles[SlaveHandle], Channel);
	return 0;
}