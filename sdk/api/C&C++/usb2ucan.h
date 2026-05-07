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
#include "offline_type.h"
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
	unsigned int    BaudRate;     ///<波特率，单位为bps
	unsigned int    RxTimeOutUs;  ///<接收数据超时时间，单位为微秒
	unsigned char   WordLength;   ///<数据位宽，0-8bit,1-9bit,2-7bit
	unsigned char   StopBits;     ///<停止位宽，0-1bit,1-0.5bit,2-2bit,3-1.5bit
	unsigned char   Parity;       ///<奇偶校验，0-无,1-偶校验,2-奇校验
	unsigned char   MsbFirst;     ///<0-低位优先，1-高位优先
	unsigned char   ResEnable;    ///<0-禁止终端电阻，1-使能终端电阻
	unsigned char   MasterMode;   ///<0-从机模式，用于监控数据，1-主机模式，可以发送数据
	unsigned char   BreakBits;    ///<发送同步间隔长度
	unsigned char   VbatOut;      ///<控制VBAT输出电压，0-不输出，1-输出12V，2-输出5V
	unsigned char   BusProtocol;  ///<总线类型，0-自定义协议，1-ELMOS公司协议
}UCAN_CONFIG;

/**
 * @brief  适用于ELMOS芯片的UCAN帧结构体定义
 */
typedef struct {
	unsigned int    Timestamp;      ///<接收到信息帧时的时间标识，从UCAN控制器初始化开始计时。单位为us
	unsigned char   TimestampHigh;  ///<时间戳高位
	unsigned char   HeadType;       ///<帧头类型,0-HD4读数据，1-HD4写数据，2-HD3读数据，3-HD3写数据
	unsigned short  MsgSendTimes;   ///<当前帧发送次数
	unsigned char   BreakBits;      ///<发送数据时break长度
	unsigned char   DataLen;		///<Data里面包含的有效数据字节数
	unsigned char   Sync;           ///<一般固定为0x55
	unsigned char   MemAddr;        ///<memory address
	unsigned char   DevAddr;        ///<device address
	unsigned char   LiveCount;      ///<4字节头才会用到
	unsigned char   HeadCrc;        ///<帧头CRC
	unsigned char   HeadAck;        ///<发送头后的响应字节
	unsigned char   Data[20];       ///<数据
	unsigned char   DataCrc;        ///<数据CRC
	unsigned char   DataAck;        ///<发送数据后的响应字节
	unsigned char   Flags;          ///<帧标志位，bit[1..0]-通道号,bit[2]-帧头应答标志，bit[3]-数据应答标志，bit[4]-帧头校验错误，bit[5]-数据校验错误
	unsigned char   _Res1;          ///<保留字节
}UCAN_MSG;

/**
 * @brief  通用的UCAN数据结构体定义
 */
typedef struct {
	unsigned int    Timestamp;      ///<接收到信息帧时的时间标识，从UCAN控制器初始化开始计时。单位为us
	unsigned char   TimestampHigh;  ///<时间戳高位
	unsigned char   HaveBreak;      ///<当前帧是否包含了BREAK
	unsigned char   DataLen;        ///<Data里面包含的有效字节数
	unsigned char   Flags;          ///<帧标志位，bit[1..0]-通道号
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
#define UCAN_ERR_PARAMETER		 (-5)  ///<参数错误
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
 * @brief 执行UCAN帧调度表，可以使用该函数实现发送数据或者读取数据
 * @param DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
 * @param Index UCAN通道号，0-CAN1，1-CAN2
 * @param pMsg 待发送的调度表帧数组
 * @param MsgLen 待发送的调度表帧数
 * @param SendTimes 调度表里面的帧数据循环发送次数，若设置为0xFFFFFFFF则会循环执行，直到调用 @ref UCAN_MasterStopSch 函数为止
 * @param ReadBackFlag 回读调度表执行帧标志，0-不回读，1-底层会存储调度表发送的帧到数据缓冲区，通过调用 @ref UCAN_GetMsg 函数可以获取到调度表发送的帧数据
 * @return 函数执行状态
 * @retval 0 函数调用成功
 * @retval <0 函数调用失败
 */
int WINAPI  UCAN_MasterStartSch(int DevHandle, unsigned char UCANIndex, UCAN_MSG* pMsg, unsigned int MsgLen, unsigned int SendTimes, unsigned char ReadBackFlag);

/**
 * @brief  停止执行调度表
 * @param DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
 * @param Index UCAN通道号，0-CAN1，1-CAN2
 * @return 函数执行状态
 * @retval 0 函数调用成功
 * @retval <0 函数调用失败
 */
int WINAPI  UCAN_MasterStopSch(int DevHandle, unsigned char UCANIndex);

/**
 * @brief  停止UCAN总线，调用该函数后盖总线无法继续使用，需要继续使用需要重新调用 @ref UCAN_Init 函数对总线进行初始化
 * @param DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
 * @param Index UCAN通道号，0-CAN1，1-CAN2
 * @return 函数执行状态
 * @retval 0 函数调用成功
 * @retval <0 函数调用失败
 */
int WINAPI  UCAN_Stop(int DevHandle, unsigned char UCANIndex);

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

/**
 * @brief  获取CAN起始时间戳，该时间戳可以转换成实际的时间
 * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
 * @param  UCANIndex CAN通道号，0-CAN1，1-CAN2
 * @return CAN起始时间戳
 * @retval <0 函数调用失败
 */
long long WINAPI UCAN_GetStartTime(int DevHandle, unsigned char UCANIndex);

/**
 * @brief  复位时间戳，复位后起始时间戳为当前时间
 * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
 * @param  UCANIndex CAN通道号，0-CAN1，1-CAN2
 * @return 函数执行状态
 * @retval <0 函数调用失败
 */
int WINAPI UCAN_ResetStartTime(int DevHandle, unsigned char UCANIndex);

/**
 * @brief  设置数据起始时间戳，主要用于将数据时间戳转换成实时时间用
 * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
 * @param  UCANIndex CAN通道号，0-CAN1，1-CAN2
 * @param  StartTimeMs 开始记录数据的起始时间戳，该时间戳为实时时间戳
 * @return 函数执行状态
 * @retval <0 函数调用失败
 */
int WINAPI UCAN_SetStartTime(int DevHandle, unsigned char UCANIndex, long long StartTimeMs);


#ifdef __cplusplus
}
#endif

/** @} USB转UCAN*/
#endif