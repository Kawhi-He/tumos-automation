/**
 * @file   USB2XXX_CAN_Test.cpp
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
#include "usb2ucan.h"
#if _WIN32
#include <windows.h>
#pragma comment(lib,"USB2XXX.lib")
#endif

int main(int argc, const char* argv[])
{
#if GET_FIRMWARE_INFO
    DEVICE_INFO DevInfo;
#endif
    int DevHandle[10];
    int UCANIndex = 0;//0-CAN1,1-CAN2
    int DevIndex=1;
    bool state;
    int ret;
    UCAN_RAW_MSG MsgBuffer[10240];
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
    state = USB_OpenDevice(DevHandle[DevIndex]);
    if(!state){
        printf("Open device[%08X] error!\n",DevHandle[DevIndex]);
        return 0;
    }else{
        printf("Open device[%08X] success!\n",DevHandle[DevIndex]);
    }
#if GET_FIRMWARE_INFO
    char FunctionStr[256]={0};
    //获取设备固件相关信息
    state = DEV_GetDeviceInfo(DevHandle[0],&DevInfo,FunctionStr);
    if(!state){
        printf("Get device infomation error!\n");
        return 0;
    }else{
        printf("Firmware Info:\n");
	    printf("Firmware Name:%s\n",DevInfo.FirmwareName);
        printf("Firmware Build Date:%s\n",DevInfo.BuildDate);
        printf("Firmware Version:v%d.%d.%d\n",(DevInfo.FirmwareVersion>>24)&0xFF,(DevInfo.FirmwareVersion>>16)&0xFF,DevInfo.FirmwareVersion&0xFFFF);
        printf("Hardware Version:v%d.%d.%d\n",(DevInfo.HardwareVersion>>24)&0xFF,(DevInfo.HardwareVersion>>16)&0xFF,DevInfo.HardwareVersion&0xFFFF);
    }
#endif
    //获取CAN波特率参数并初始化配置CAN
    UCAN_CONFIG UCANConfig;
    UCANConfig.BaudRate = 500000;
    UCANConfig.MasterMode = 0;
    UCANConfig.MsbFirst = 0;
    UCANConfig.Parity = 0;
    UCANConfig.ResEnable = 1;
    UCANConfig.RxTimeOutUs = 2000;
    UCANConfig.StopBits = 1;
    UCANConfig.WordLength = 0;
    ret = UCAN_Init(DevHandle[DevIndex],UCANIndex,&UCANConfig);
    if(ret != UCAN_SUCCESS){
        printf("Config UCAN failed!\n");
        return 0;
    }else{
        printf("Config UCAN Success!\n");
    }
    for(int t=0;t<5000;t++){
        CanNum = UCAN_GetRawMsg(DevHandle[DevIndex],UCANIndex,MsgBuffer,10240);
        if(CanNum > 0){
            printf("CanNum = %d\n",CanNum);
            for(int i=0;i<CanNum;i++){
                printf("CanMsg[%d].BREAK = %d\n",i,MsgBuffer[i].HaveBreak);
                printf("CanMsg[%d].TimeStamp = %.6f s\n",i,(MsgBuffer[i].Timestamp|((uint64_t)MsgBuffer[i].TimestampHigh<<32))/1000000.0);
                printf("CanMsg[%d].Data = ",i);
                for(int j=0;j<MsgBuffer[i].DataLen;j++){
                    printf("%02X ",MsgBuffer[i].Data[j]);
                }
                printf("\n");
            }
        }else if(CanNum == 0){
            //printf("No CAN data!\n");
        }else{
            printf("Get CAN data error!\n");
            break;
        }
#ifdef _WIN32
        Sleep(1000);
#else
        usleep(100*1000);
#endif
    }
    //关闭设备
    USB_CloseDevice(DevHandle[0]);
	return 0;
}

