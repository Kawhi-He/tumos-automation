/**
 * @file   usb2elins.h
 * @brief  USB转ELINS相关函数和数据类型定义
 * @author wdluo(wdluo@toomoss.com)
 * @version 1.0
 * @date 2022-10-05
 * @copyright Copyright (c) 2022 重庆图莫斯电子科技有限公司
 */
#ifndef __USB2ELINS_H_
#define __USB2ELINS_H_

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
  *@defgroup USB转ELINS
  * @{
  * @brief USB转ELINS接口函数和数据类型定义
 */

 /**
  *@name 函数返回错误值宏定义
  *@brief 函数调用出错后返回值定义
  *@{
 */
#define ELINS_SUCCESS             (0)   ///<函数执行成功
#define ELINS_ERR_NOT_SUPPORT     (-1)  ///<适配器不支持该函数
#define ELINS_ERR_USB_WRITE_FAIL  (-2)  ///<USB写数据失败
#define ELINS_ERR_USB_READ_FAIL   (-3)  ///<USB读数据失败
#define ELINS_ERR_CMD_FAIL        (-4)  ///<命令执行失败
#define ELINS_ERR_PARAMETER       (-5)  ///<参数错误
 /** @} */

 /**
  *@name 命令定义
  *@brief 命令值宏定义
  *@{
 */
#define ELINS_CMD_SDW   0x02    ///<Single Device Write
#define ELINS_CMD_SDR   0x03    ///<Single Device Read
#define ELINS_CMD_BW    0x04    ///<Broadcast Write
#define ELINS_CMD_EBW   0x05    ///<Enhance Broadcast Write
#define ELINS_CMD_ESDW  0x06    ///<Enhance Single Device Write
#define ELINS_CMD_ESDR  0x07    ///<Enhance Single Device Read
 /** @} */

 /**
  *@name 帧状态定义
  *@brief 帧状态定义，一个位定义一个状态
  *@{
 */
#define ELINS_STATUS_NACK   0x01    ///<写无应答(非广播帧)
#define ELINS_STATUS_RNRES  0x02    ///<读数据无应答
#define ELINS_STATUS_ECRC   0x04    ///<CRC校验错误
#define ELINS_STATUS_FERR   0x08    ///<帧异常，实际字节数跟规定的不匹配
#define ELINS_STATUS_DLEN   0x10    ///<实际数据字节数跟帧头字节数不匹配
#define ELINS_STATUS_ECMD   0x20    ///<CMD的P0或者P1错误
 /** @} */

 /**
  *@name ELINS帧结构体
  *@brief  ELINS帧类型定义
  */
typedef  struct  _ELINS_MSG
{
    unsigned char DataLen;          ///<Data域中有效数据字节数
    unsigned char BreakBits;        ///<发送同步间隔宽度，一般为13
    unsigned char Status;           ///<当前帧状态指示，比如帧数据异常可以在这里显示
    unsigned char Flags;            ///<bit[0..1]表示通道号
    unsigned char SYNC;             ///<固定为0x55
    unsigned char TimeStampHigh;    ///<时间戳高位
    unsigned short MsgSendTimes;    ///<当前帧发送次数
    unsigned int  TimeStamp;        ///<接收帧时为时间戳低位，单位为10us，发送数据时为帧间隔时间，单位为微秒(us)
    unsigned char CmdCode;          ///<命令
    unsigned char DevID;            ///<设备ID
    unsigned short RegAddr;         ///<寄存器地址
    unsigned short Crc16;           ///<CRC校验数据，发送时不用填，底层会自动计算，读取时为读到的实际校验数据
    unsigned char Data[64];         ///<数据存储数组，数组里面的有效数据通过DataLen决定
    unsigned char ACKValue[4];      ///<发送需要应答的帧时存储应答数据
    unsigned char _Res[2];
}ELINS_MSG;
/** @} */

 /**
  *@name ELINS调度表信息
  *@brief  ELINS调度表信息定义
  */
typedef struct _ELINS_SCH_INFO {
    unsigned int    SchSendTimes;///<调度表发送次数，若为0xFFFFFFFF,表示一直循环发送
    unsigned int    SchSendIndex;///<当前调度表发送次数
    unsigned int    MsgSendIndex;///<当前帧发送次数索引
    unsigned int    AllMsgLen;   ///<调度表里面包含帧数
    unsigned short  MsgIndex;    ///<当前发送帧在调度表里面的索引
    unsigned char   RunFlag;     ///<调度表运行标志
    unsigned char   SaveTxMsg;
}ELINS_SCH_INFO;
/** @} */

#ifdef __cplusplus
extern "C"
{
#endif

/**
 * @brief  ELINS总线初始化，在使用ELINS相关函数之前必须先调用该函数
 * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
 * @param  Index ELINS通道号，0-CAN1，1-CAN2
 * @param  BaudRate ELINS总线波特率值，单位为bps，最小值为2000，最大值为5000000
 * @param  MasterMode ELINS工作模式，0-从机，1-主机
 * @param  ResEnable 终端电阻配置，0-禁止，1-使能
 * @param  Ver ELINS版本号，0-支持iND83080/081,1-支持iND83220，2-支持iND83010
 * @return 函数执行状态
 * @retval 0 函数调用成功
 * @retval <0 函数调用失败
 */
int WINAPI  ELINS_Init(int DevHandle, unsigned char Index, unsigned int BaudRate, unsigned char MasterMode, unsigned char ResEnable, unsigned char Ver);

/**
 * @brief  设置接收数据时等待对方响应数据超时时间
 * @param DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
 * @param Index ELINS通道号，0-CAN1，1-CAN2
 * @param TimeUs 等待对方响应数据超时时间，单位为us，最大值为65536微秒
 * @return 函数执行状态
 * @retval 0 函数调用成功
 * @retval <0 函数调用失败
 */
int WINAPI  ELINS_SetRevTime(int DevHandle, unsigned char Index,int TimeUs);

/**
 * @brief 执行ELINS帧调度表，可以使用该函数实现发送数据或者读取数据
 * @param DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
 * @param Index ELINS通道号，0-CAN1，1-CAN2
 * @param pMsg 待发送的调度表帧数组
 * @param MsgLen 待发送的调度表帧数
 * @param SendTimes 调度表里面的帧数据循环发送次数，若设置为0xFFFFFFFF则会循环执行，直到调用 @ref ELINS_MasterStopSch 函数为止
 * @param ReadBackFlag 回读调度表执行帧标志，0-不回读，1-底层会存储调度表发送的帧到数据缓冲区，通过调用 @ref ELINS_GetMsg 函数可以获取到调度表发送的帧数据
 * @return 函数执行状态
 * @retval 0 函数调用成功
 * @retval <0 函数调用失败
 */
int WINAPI  ELINS_MasterStartSch(int DevHandle, unsigned char Index, ELINS_MSG* pMsg, unsigned int MsgLen, unsigned int SendTimes, unsigned char ReadBackFlag);

/**
 * @brief  获取帧缓冲区中的帧数据，这些帧可能是主机模式发送的数据，也可能是从机模式接收到的数据
 * @param DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
 * @param Index ELINS通道号，0-CAN1，1-CAN2
 * @param pMsg 存储帧数据的帧数组
 * @param BufferSize 帧数组大小
 * @return 函数执行状态
 * @retval 0 函数调用成功
 * @retval <0 函数调用失败
 */
int WINAPI  ELINS_GetMsg(int DevHandle, unsigned char Index, ELINS_MSG* pMsg, unsigned int BufferSize);

/**
 * @brief  停止执行调度表
 * @param DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
 * @param Index ELINS通道号，0-CAN1，1-CAN2
 * @return 函数执行状态
 * @retval 0 函数调用成功
 * @retval <0 函数调用失败
 */
int WINAPI  ELINS_MasterStopSch(int DevHandle, unsigned char Index);

/**
 * @brief  停止ELINS总线，调用该函数后盖总线无法继续使用，需要继续使用需要重新调用 @ref ELINS_Init 函数对总线进行初始化
 * @param DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
 * @param Index ELINS通道号，0-CAN1，1-CAN2
 * @return 函数执行状态
 * @retval 0 函数调用成功
 * @retval <0 函数调用失败
 */
int WINAPI  ELINS_Stop(int DevHandle, unsigned char Index);

/**
 * @brief  获取启动ELINS总线时的实时时间戳，单位为毫秒，可以将该时间戳转换为实时时间
 * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
 * @param  Index ELINS通道号，0-CAN1，1-CAN2
 * @return 获取到的时间戳
 */
long long WINAPI  ELINS_GetStartTime(int DevHandle, unsigned char Index);

/**
 * @brief  获取当前调度表执行信息，可以通过调用该函数获取帧发送情况
 * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
 * @param  Index ELINS通道号，0-CAN1，1-CAN2
 * @param  pSchRunFlag 调度表运行状态存储指针
 * @param  pSchSendTimes 调度表发送次数存储指针
 * @param  pAllMsgNum 调度表里面总帧数指针
 * @param  pCurrentMsgIndex 调度表当前正在发送的帧索引号指针
 * @return 获取到的时间戳
 */
int WINAPI  ELINS_GetSchInfo(int DevHandle, unsigned char Index, ELINS_SCH_INFO *pSchInfo);

#ifdef __cplusplus
}
#endif

/** @} USB转ELINS*/
#endif


