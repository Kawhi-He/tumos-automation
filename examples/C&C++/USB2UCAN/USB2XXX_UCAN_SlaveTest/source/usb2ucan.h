/**
 * @file   usb2ucan.h
 * @brief  USB转UCAN相关函数和数据类型定义
 * @author wdluo(wdluo@toomoss.com)
 * @version 1.0
 * @date 2025-09-11
 * @copyright Copyright (c) 2025 重庆图莫斯电子科技有限公司
 */
#ifndef __USB2UCAN_H_
#define __USB2UCAN_H_

#include <stdint.h>
#ifdef _WIN32
#include <Windows.h>
#else
#include <unistd.h>
#ifndef WINAPI
#define WINAPI
#endif
#endif
 /**
  *@defgroup USB转UCAN
  * @{
  * @brief USB转UCAN接口函数和数据类型定义
 */

 /**
  * @brief  UCAN初始化结构体定义
  */
typedef struct {
	unsigned int    BaudRate;     //波特率，单位为bps
	unsigned char   WordLength;   //数据位宽，0-8bit,1-9bit,2-7bit
	unsigned char   StopBits;     //停止位宽，0-1bit,1-0.5bit,2-2bit,3-1.5bit
	unsigned char   Parity;       //奇偶校验，0-No,4-Even,6-Odd
	unsigned char   MsbFirst;     //0-先发送LSB，1-先发送MSB
	unsigned char   ResEnable;    //0-禁止终端电阻，1-使能终端电阻
	unsigned char   RxTimeOutUs;    //接收数据超时时间，单位为微秒
	unsigned char   MasterMode;   //0-从机模式，用于监控数据，1-主机模式，可以发送数据
}UCAN_CONFIG;

/**
 * @brief  适用于ELMOS芯片的UCAN帧结构体定义
 */
typedef struct {
	unsigned int    Timestamp;      ///<接收到信息帧时的时间标识，从UCAN控制器初始化开始计时。单位为us
	unsigned char   TimestampHigh;  ///<时间戳高位
	unsigned char   HeadType;       ///<帧头类型
	unsigned char   BreakBits;      ///<发送数据时break长度
	unsigned char   Sync;           ///<一般固定为0x55
	unsigned char   MemAddr;        ///<memory address
	unsigned char   DevAddr;        ///<device address
	unsigned char   LiveCount;      ///<4字节头才会用到
	unsigned char   HeadCrc;        ///<帧头CRC
	unsigned char   HeadRes;        ///<发送头后的响应字节
	unsigned char   Data[20];       ///<数据
	unsigned char   DataCrc;        ///<数据CRC
	unsigned char   DataRes;        ///<发送数据后的响应字节
	unsigned char   _Res0;          ///<保留字节
}UCAN_MSG;

/**
 * @brief  通用的UCAN数据结构体定义
 */
typedef struct {
	unsigned int    Timestamp;      ///<接收到信息帧时的时间标识，从UCAN控制器初始化开始计时。单位为us
	unsigned char   TimestampHigh;  ///<时间戳高位
	unsigned char   HaveBreak;      ///<当前帧是否包含了BREAK
	unsigned char   DataLen;        ///<Data里面包含的有效字节数
	unsigned char   _Res;           ///<保留字节
	unsigned char   Data[64];       ///<数据
}UCAN_RAW_MSG;

/**
 *@name 函数返回错误值宏定义
 *@brief 函数调用出错后返回值定义
 *@{
*/
#define UCAN_SUCCESS             (0)   ///<函数执行成功
#define UCAN_ERR_NOT_SUPPORT     (-1)  ///<适配器不支持该函数
#define UCAN_ERR_USB_WRITE_FAIL  (-2)  ///<USB写数据失败
#define UCAN_ERR_USB_READ_FAIL   (-3)  ///<USB读数据失败
#define UCAN_ERR_CMD_FAIL        (-4)  ///<命令执行失败
/** @} */

#ifdef __cplusplus
extern "C"
{
#endif

/**
* @brief  初始化UCAN总线，使用UCAN功能时必须调用
* @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
* @param  UCANIndex CAN通道号，0-CAN1，1-CAN2
* @param[in]  pConfig UCAN初始化相关参数，具体可以参考 @ref UCAN_CONFIG
* @return 函数执行状态
* @retval =0 函数执行成功
* @retval <0 函数调用失败
*/
int WINAPI UCAN_Init(int DevHandle, unsigned char UCANIndex, UCAN_CONFIG* pConfig);

/**
* @brief  获取UCAN原始数据
* @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
* @param  UCANIndex CAN通道号，0-CAN1，1-CAN2
* @param[out]  pUCANRawMsg 存储UCAN消息数据缓冲区指针，若想单次获取较多的数据，可以把缓冲区设置大点
* @param  BufferSize UCAN消息缓冲区大小
* @return 函数执行状态
* @retval =0 函数执行成功
* @retval <0 函数调用失败
*/
int WINAPI UCAN_GetRawMsg(int DevHandle, unsigned char UCANIndex, UCAN_RAW_MSG* pUCANRawMsg,int BufferSize);

#ifdef __cplusplus
}
#endif

/** @} USB转UCAN*/
#endif