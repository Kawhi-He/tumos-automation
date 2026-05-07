/**
 * @file   USB2XXX_DIO_Test.cpp
 * @brief  CAN总线数据收发测试
 * @author wdluo(wdluo@toomoss.com)
 * @version 1.0
 * @date 2022-11-16
 * @copyright Copyright (c) 2022 重庆图莫斯电子科技有限公司
 */
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include "usb_device.h"
#include "usb2dio.h"
#if _WIN32
#include <windows.h>
#pragma comment(lib,"USB2XXX.lib")
#endif

#define OUTPUT_TEST   0
#define INPUT_TEST    1

int main(int argc, const char* argv[])
{
#if GET_FIRMWARE_INFO
    DEVICE_INFO DevInfo;
#endif
    int DevHandle[10];
    bool state;
    int ret;
    int CanNum;
    //打印动态库编译日期
    char dllBuildDateTime[64]={0};
    DEV_GetDllBuildTime(dllBuildDateTime);
    printf("DLL Build Date Time = %s\n",dllBuildDateTime);
    //扫描设备，必须调用
    ret = USB_ScanDevice(DevHandle);
    if(ret <= 0){
        printf("No device connected!\n");
        getchar();
        return 0;
    }else{
        printf("USB_ScanDevice ret=%d\n",ret);
    }
    //打开设备，必须调用
    state = USB_OpenDevice(DevHandle[0]);
    if(!state){
        printf("Open device error!\n");
        return 0;
    }
#if OUTPUT_TEST
    ret = DIO_Init(DevHandle[0],DIO_PIN_DO0|DIO_PIN_DO1|DIO_PIN_DO2|DIO_PIN_DO3);
    if(ret != DIO_SUCCESS){
        printf("DIO_Init Failed!\n");
        return 0;
    }else{
        printf("DIO_Init Success!\n");
    }
    for(int t=0;t<20;t++){
        ret = DIO_SetPins(DevHandle[0],DIO_PIN_DO0|DIO_PIN_DO1|DIO_PIN_DO2|DIO_PIN_DO3);
        if(ret<0){
            printf("DIO_SetPins Failed!\n");
            return 0;
        }
        //延时
#ifdef _WIN32
        Sleep(500);
#else
        usleep(500*1000);
#endif
        ret = DIO_ResetPins(DevHandle[0],DIO_PIN_DO0|DIO_PIN_DO1|DIO_PIN_DO2|DIO_PIN_DO3);
        if(ret<0){
            printf("DIO_SetPins Failed!\n");
            return 0;
        }
#ifdef _WIN32
        Sleep(500);
#else
        usleep(500*1000);
#endif
    }
#endif
#if INPUT_TEST
    ret = DIO_Init(DevHandle[0],DIO_PIN_DI0|DIO_PIN_DI1|DIO_PIN_DI2|DIO_PIN_DI3);
    if(ret != DIO_SUCCESS){
        printf("DIO_Init Failed!\n");
        return 0;
    }else{
        printf("DIO_Init Success!\n");
    }
    for(int t=0;t<100;t++){
        int PinState = DIO_ReadPins(DevHandle[0],DIO_PIN_DI0|DIO_PIN_DI1|DIO_PIN_DI2|DIO_PIN_DI3);
        if(PinState<0){
            printf("DIO_ReadPins Failed!\n");
            return 0;
        }else{
            printf("KEY_P10=%d,KEY_P11=%d,KEY_P13=%d,KEY_P14=%d\n",((PinState&DIO_PIN_DI0)?1:0),((PinState&DIO_PIN_DI1)?1:0),((PinState&DIO_PIN_DI2)?1:0),((PinState&DIO_PIN_DI3)?1:0));
        }
    //延时
#ifdef _WIN32
        Sleep(100);
#else
        usleep(100*1000);
#endif
    }
#endif
    //关闭设备
    USB_CloseDevice(DevHandle[0]);
	return 0;
}

