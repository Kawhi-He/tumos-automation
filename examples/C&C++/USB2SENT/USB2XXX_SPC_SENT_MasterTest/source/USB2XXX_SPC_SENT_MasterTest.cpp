  /*
  ******************************************************************************
  * @file     : USB2XXX_SENT_Test.cpp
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
#include "usb2sent.h"

#define MASTER_MODE 1

int main(int argc, const char* argv[])
{
#if GET_FIRMWARE_INFO
    DEVICE_INFO DevInfo;
#endif
    int DevHandles[10];
    int Channel = 0;//0-LIN1输出,1-LIN2输出
    bool state;
    int ret;
    //扫描查找设备
    ret = USB_ScanDevice(DevHandles);
    if (ret <= 0) {
        printf("No device connected!\n");
        return 0;
    }
    //打开设备
    state = USB_OpenDevice(DevHandles[0]);
    if (!state) {
        printf("Open device error!\n");
        return 0;
    }
#if GET_FIRMWARE_INFO
    char FunctionStr[256] = { 0 };
    //获取固件信息
    state = DEV_GetDeviceInfo(DevHandle[0], &DevInfo, FunctionStr);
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
    //初始化配置SENT
    SENT_CONFIG SentConfig;
    SentConfig.TicksTimeUs = 3;
    SentConfig.LowTicks = 5;
    SentConfig.MasterMode = 1|SENT_SPC;//使能SPC模式
    SentConfig.NibbleNum = 0;
    SentConfig.PausePulseTicks = 1;
    SentConfig.IdleLevel = 1;
    ret = SENT_Init(DevHandles[0], Channel, &SentConfig);
    if (ret != SENT_SUCCESS) {
        printf("Config SENT failed!\n");
        return 0;
    }
    else {
        printf("Config SENT Success!\n");
    }
#if MASTER_MODE
    //Enhanced serial message format with 12-bit data field and 8-bit message id
    //Enhanced serial message format with 16-bit data field and 4-bit message id
    SENT_MSG SentMsg[2];
    for (int i = 0;i < 2;i++) {
        SentMsg[i].Timestamp = 10;//帧间隔时间
        SentMsg[i].TimestampHigh = 1;//当前帧发送次数
        SentMsg[i].MsgType = 1|SENT_MSGTYPE_SPC;
        SentMsg[i].Status = 0;
        SentMsg[i].Tmtr = 56*100;
        SentMsg[i].Tmlow = 12*100;
    }
    ret = SENT_StartSPCMsgTable(DevHandles[0], Channel, SentMsg, 2, 0xFFFFFFFF);
    if (ret != SENT_SUCCESS) {
        printf("Send SENT failed!\n");
        return 0;
    }
    else {
        printf("Send SENT Success!\n");
    }
    //接收发送出去的数据
    for (int t = 0;t < 100;t++) {
        SENT_MSG msg[1000];
        ret = SENT_GetMsg(DevHandles[0], Channel, msg);
        for (int i = 0;i < ret;i++) {
            uint64_t tms = (uint64_t)(((uint64_t)msg[i].TimestampHigh<<32)|msg[i].Timestamp)/10;
            printf("[%.6f][%02X]:",tms/1000.0, msg[i].MsgType);
            if ((msg[i].MsgType&0x7) == 1) {
                printf(" %02X", msg[i].Status);
                uint8_t dlc = ((msg[i].Status >> 4) & 0xF);
                for (int j = 0;j < dlc;j++) {
                    printf(" %02X", msg[i].Data[j]);
                }
                printf(" %02X\n", msg[i].crc);
            }
            else if ((msg[i].MsgType & 0x7) == 2) {
                printf(" [%d]ID=%02X DATA=%02X CRC=%02X\n", msg[i].MsgType, msg[i].Data[0], msg[i].Data[1], msg[i].crc);
            }
            else if ((msg[i].MsgType & 0x7) == 3) {
                printf(" [%d]ID=%02X DATA=%04X CRC=%02X\n", msg[i].MsgType, msg[i].Data[0], ((msg[i].Data[1]&0xF) << 8) | msg[i].Data[2], msg[i].crc);
            }
            else if ((msg[i].MsgType & 0x7) == 4) {
                printf(" [%d]ID=%02X DATA=%04X CRC=%02X\n", msg[i].MsgType, msg[i].Data[0], (msg[i].Data[1] << 8) |  msg[i].Data[2], msg[i].crc);
            }
        }
        Sleep(10);
    }
    SENT_StopFastMsgTable(DevHandles[0], Channel);
#else
    //接收收到的数据
    for (int t = 0;t < 10;t++) {
        SENT_MSG msg[1000];
        ret = SENT_GetMsg(DevHandles[0], Channel, msg);
        for (int i = 0;i < ret;i++) {
            printf("[%02d:%02d:%03d][%02X]:",(msg[i].Timestamp / 600000) % 24, (msg[i].Timestamp / 10000) % 60, (msg[i].Timestamp / 10) % 1000, msg[i].MsgType);
            if ((msg[i].MsgType&0xF) == 1) {
                printf(" %02X", msg[i].Status);
                for (int j = 0;j < ((msg[i].Status >> 4) & 0xF);j++) {
                    printf(" %02X", msg[i].Data[j]);
                }
                printf(" %02X\n", msg[i].crc);
            }
            else if ((msg[i].MsgType & 0xF) == 2) {
                printf(" [%d]ID=%02X DATA=%02X CRC=%02X\n", msg[i].MsgType, msg[i].Data[0], msg[i].Data[1], msg[i].crc);
            }
            else if ((msg[i].MsgType & 0xF) == 3) {
                printf(" [%d]ID=%02X DATA=%04X CRC=%02X\n", msg[i].MsgType, msg[i].Data[0], ((msg[i].Data[1]&0xF) << 8) | msg[i].Data[2], msg[i].crc);
            }
            else if ((msg[i].MsgType & 0xF) == 4) {
                printf(" [%d]ID=%02X DATA=%04X CRC=%02X\n", msg[i].MsgType, msg[i].Data[0], (msg[i].Data[1] << 8) |  msg[i].Data[2], msg[i].crc);
            }
        }
        Sleep(10);
    }
#endif
	return 0;
}

