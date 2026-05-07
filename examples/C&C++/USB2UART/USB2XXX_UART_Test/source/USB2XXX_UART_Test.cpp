  /*
  ******************************************************************************
  * @file     : USB2XXXUARTTest.cpp
  * @Copyright: usbxyz 
  * @Revision : ver 1.0
  * @Date     : 2014/12/19 9:33
  * @brief    : USB2XXX UART test demo
  ******************************************************************************
  * @attention
  *
  * Copyright 2009-2014, usbxyz.com
  * http://www.toomoss.com/
  * All Rights Reserved
  * 
  ******************************************************************************
  */
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include "usb_device.h"
#include "usb2uart.h"


int main(int argc, const char* argv[])
{
    DEVICE_INFO DevInfo;
    UART_CONFIG UARTConfig;
    int DevHandle[10];
    int UARTIndex = 0;
    bool state;
    int ret;
    unsigned char WriteBuffer[8];
    unsigned char ReadBuffer[20480];
    //扫描查找设备
    ret = USB_ScanDevice(DevHandle);
    if(ret <= 0){
        printf("No device connected!\n");
        return 0;
    }
    //打开设备
    state = USB_OpenDevice(DevHandle[0]);
    if(!state){
        printf("Open device error!\n");
        return 0;
    }
    //获取固件信息
    state = DEV_GetDeviceInfo(DevHandle[0],&DevInfo,NULL);
    if(!state){
        printf("Get device infomation error!\n");
        return 0;
    }else{
	    printf("Firmware Name:%s\n",DevInfo.FirmwareName);
        printf("Firmware Build Date:%s\n",DevInfo.BuildDate);
        printf("Firmware Version:v%d.%d.%d\n",(DevInfo.FirmwareVersion>>24)&0xFF,(DevInfo.FirmwareVersion>>16)&0xFF,DevInfo.FirmwareVersion&0xFFFF);
        printf("Hardware Version:v%d.%d.%d\n",(DevInfo.HardwareVersion>>24)&0xFF,(DevInfo.HardwareVersion>>16)&0xFF,DevInfo.HardwareVersion&0xFFFF);
	    printf("Firmware Functions:%08X\n",DevInfo.Functions);
    }

    //配置UART总线相关参数
    UARTConfig.BaudRate = 5000000;
    UARTConfig.Parity = UART_PARITY_NONE;
    UARTConfig.StopBits = UART_STOP_BITS_1;
    UARTConfig.WordLength = UART_WORD_LENGTH_8BIT;//如果使能了校验位，则需要用9位模式发送数据
    UARTConfig.TEPolarity = 0x24;//使能上拉电阻或者终端电阻
    ret = UART_Init(DevHandle[0],UARTIndex,&UARTConfig);
    if(ret != UART_SUCCESS){
        printf("Initialize device error!\n");
        return 0;
    }
    return 0;
    //UART发送数据
#if 0
    for(int i=0;i<sizeof(WriteBuffer);i++){
        WriteBuffer[i] = 0xA0+i;
    }
    //UART_WriteBytesInterval(DevHandle[0],UARTIndex,WriteBuffer,sizeof(WriteBuffer),5);
    UART_ClearData(DevHandle[0],UARTIndex);
    ret = UART_WriteBytesWithBreak(DevHandle[0],UARTIndex,13,WriteBuffer,sizeof(WriteBuffer));
    if(ret != UART_SUCCESS){
        printf("UART write data error!\n");
        return 0;
    }
#endif
#if 1
    WriteBuffer[0]=0x55;
    WriteBuffer[1]=0x80;
    UART_ClearData(DevHandle[0],UARTIndex);
    ret = UART_WriteReadBytesWithBreak(DevHandle[0],UARTIndex,13,WriteBuffer,2,ReadBuffer,11,10);
    if(ret > 0){
        printf("Read:");
        for(int i=0;i<ret;i++){
            printf("%02X ",ReadBuffer[i]);
            if(((i+1)%16)==0){
                printf("\n");
            }
        }
    }else if(ret < 0){
        printf("ret = %d\n",ret);
    }
    printf("\n");
#endif
    /*for(int i=0;i<2;i++){
        ret = UART_WriteBytesAsyncWithBreak(DevHandle[0],UARTIndex,13,WriteBuffer,sizeof(WriteBuffer));
        if(ret != UART_SUCCESS){
            printf("UART async write data error!\n");
            return 0;
        }
    }*/
    //Sleep(100);
    //UART接收数据
    printf("Read Bytes:\n");
    int ReadDataNum = 0;
    int Time = 2000;
    while(Time > 0){
        ret = UART_ReadBytes(DevHandle[0],UARTIndex,ReadBuffer,10);
        if(ret > 0){
            ReadDataNum += ret;
            for(int i=0;i<ret;i++){
                printf("%02X ",ReadBuffer[i]);
                if(((i+1)%16)==0){
                    printf("\n");
                }
            }
            //printf("ret = %d\n",ret);
            printf("\nReadDataNum = %d\n",ReadDataNum);
        }else if(ret < 0){
            printf("ret = %d\n",ret);
        }
        Sleep(10);
        Time -= 10;
        if(ReadDataNum>=sizeof(WriteBuffer)){
            break;
        }
    }
    printf("Test UART_SUCCESS!\n");
    return 0;
}

