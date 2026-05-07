/**
 * @file usb2sif.h
 * @brief  USB转SIF相关函数
 * @author wdluo(wdluo@toomoss.com)
 * @version 1.0
 * @date 2022-10-04
 * @copyright Copyright (c) 2022 重庆图莫斯电子科技有限公司
 */
#ifndef __USB2SIF_H_
#define __USB2SIF_H_

#include <stdint.h>
#ifndef OS_UNIX
#include <Windows.h>
#else
#include <unistd.h>
#ifndef WINAPI
#define WINAPI
#endif
#endif
 /**
  *@defgroup USB转SIF
  * @{
  * @brief USB转SIF接口函数和数据类型定义
 */

 /**
  *@name 函数返回错误值宏定义
  *@brief 函数调用出错后返回值定义
  *@{
 */
#define SIF_SUCCESS             (0)   ///<函数执行成功
#define SIF_ERR_NOT_SUPPORT     (-1)  ///<适配器不支持该函数
#define SIF_ERR_USB_WRITE_FAIL  (-2)  ///<USB写数据失败
#define SIF_ERR_USB_READ_FAIL   (-3)  ///<USB读数据失败
#define SIF_ERR_CMD_FAIL        (-4)  ///<命令执行失败
#define SIF_ERR_PARAMETER       (-5)  ///<函数参数传入有误
#define SIF_ERR_MSG_TYPE        (-6)  ///<当前函数不支持该消息类型
 /** @} */

/**
 *@name SIF主从模式
 *@brief SIF主从模式宏定义
 *@{
*/
#define SIF_MASTER        0x01 ///<主机模式，用于模拟主节点发送数据
#define SIF_SLAVE         0x00 ///<从机模式，用于监控SIF主机发送出来的数据
#define SIF_TX            0x80 ///<发送帧标志
/** @} */

/**
 *@name SIF帧标志定义
 *@brief SIF帧标志宏定义
 *@{
*/
#define SIF_FLAGS_TX            0x80
#define SIF_FLAGS_CRC_ERR       0x04
/** @} */

/**
 *@name SIF总线空闲电平
 *@brief SIF空闲模式下总线电平
 *@{
*/
#define SIF_IDLE_HIGH     1 ///<总线空闲时为高电平，数据输出低电平脉冲
#define SIF_IDLE_LOW      0 ///<总线空闲时为低电平，数据输出高电平脉冲
/** @} */

/**
 *@name SIF初始化结构体
 *@brief  SIF初始化结构定义
 */
typedef struct _SIF_CONFIG
{
    unsigned short  SyncLowTimeUs;    ///<同步段低电平时间，单位为微秒
    unsigned short  SyncHighTimeUs;   ///<同步段高电平时间，单位为微秒
    unsigned short  Data0HighTimeUs;  ///<逻辑0高电平时间，单位为微秒
    unsigned short  Data0LowTimeUs;   ///<逻辑0低电平时间，单位为微秒
    unsigned short  Data1HighTimeUs;  ///<逻辑1高电平时间，单位为微秒
    unsigned short  Data1LowTimeUs;   ///<逻辑1低电平时间，单位为微秒
    unsigned char   MasterMode;       ///<0-从机模式，用于监控SIF数据，1-主机模式，用于发送数据
    unsigned char   IdleLevel;        ///<总线空闲状态，0-空闲低电平，1-空闲高电平
    unsigned char   VbatOut;          ///<0-不输出电压，1-输出12V，2-输出5V
    unsigned char   MaxDLC;           ///<包含校验在内的最大数据段字节数,最大不能超过20
    unsigned char   MsbFirst;         ///<先输出高位,0-先输出低位，1-先输出高位
    unsigned char   CheckType;        ///<校验算法，0-和校验，1-异或校验
}SIF_CONFIG;
/** @} */

/**
 *@name SIF帧结构体
 *@brief SIF帧结构体定义
 */
typedef struct _SIF_MSG
{
    unsigned int    Timestamp;      ///<接收到信息帧时的时间标识，从SIF控制器初始化开始计时。单位为ms
    unsigned char   TimestampHigh;  ///<时间戳高位
    unsigned char   Flags;          ///<bit7-发送帧标志，bit[6..4]-通道号，bit3-CRC错误标志
    unsigned char   Res0;           ///<保留
    unsigned char   DataLen;        ///<数据域包含的有效数据字节数，不含校验
    unsigned char   Data[20];       ///<包含校验的数据
}SIF_MSG;
/** @} */

#ifdef __cplusplus
extern "C"
{
#endif

    /**
     * @brief 初始化配置SIF总线，必须调用，否则无法正常工作
     * @param DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
     * @param Channel SIF通道号，0-SIF1，1-SIF2，2-SIF3，3-SIF4，SIF总线在硬件上是跟LIN总线共用的
     * @param[in] pConfig 初始化结构体，可以参考 @ref SIF_CONFIG 查看参数详情
     * @return 函数执行状态
     * @retval =0 函数执行成功
     * @retval !=0 函数执行失败
     */
    int WINAPI  SIF_Init(int DevHandle, unsigned char Channel, SIF_CONFIG* pConfig);

    /**
     * @brief  主机模式下手动发送SIF消息
     * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
     * @param  Channel SIF通道号，0-SIF1，1-SIF2，2-SIF3，3-SIF4，SIF总线在硬件上是跟LIN总线共用的
     * @param[in]  pSIFMsg SIF消息帧指针
     * @param  MsgNum 发送的SIF消息帧数，不能大于64帧
     * @return 函数执行状态
     * @retval =0 函数执行成功
     * @retval !=0 函数执行失败
     */
    int WINAPI  SIF_SendMsg(int DevHandle, unsigned char Channel, SIF_MSG* pSIFMsg, unsigned int MsgNum);

    /**
     * @brief  设置并启动SIF帧发送列表
     * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
     * @param  Channel SIF通道号，0-SIF1，1-SIF2，2-SIF3，3-SIF4，SIF总线在硬件上是跟LIN总线共用的
     * @param  pSIFMsg SIF消息帧指针
     * @param  MsgNum 发送的SIF消息帧数，不能大于32帧
     * @param  SendTimes 列表循环发送次数，若设置为0xFFFFFFFF则一直循环发送列表，直到调用 @ref SIF_StopMsgTable 函数为止
     * @return 函数执行状态
     * @retval =0 函数执行成功
     * @retval !=0 函数执行失败
     */
    int WINAPI  SIF_StartMsgTable(int DevHandle, unsigned char Channel, SIF_MSG* pSIFMsg, unsigned int MsgNum, unsigned int SendTimes);

    /**
     * @brief   更新SIF发送列表中的帧
     * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
     * @param  Channel SIF通道号，0-SIF1，1-SIF2，2-SIF3，3-SIF4，SIF总线在硬件上是跟LIN总线共用的
     * @param  StartMsgIndex 需要开始更新的起始帧索引，如果该索引大于原来列表大小，则将更新的帧添加到列表后面
     * @param  pSIFMsg SIF快速通道消息帧指针
     * @param  MsgNum 更新的SIF消息帧数，不能大于32帧
     * @return
     */
    int WINAPI  SIF_UpdateMsgTable(int DevHandle, unsigned char Channel, unsigned char StartMsgIndex, SIF_MSG* pSIFMsg, unsigned int MsgNum);

    /**
     * @brief  停止正在发送的SIF帧列表
     * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
     * @param  Channel SIF通道号，0-SIF1，1-SIF2，2-SIF3，3-SIF4，SIF总线在硬件上是跟LIN总线共用的
     * @return 函数执行状态
     * @retval =0 函数执行成功
     * @retval !=0 函数执行失败
     */
    int WINAPI  SIF_StopMsgTable(int DevHandle, unsigned char Channel);

    /**
     * @brief 主机模式获取已发成功发送出去的帧，从机模式获取监控到的帧
     * @param DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
     * @param Channel SIF通道号，0-SIF1，1-SIF2，2-SIF3，3-SIF4，SIF总线在硬件上是跟LIN总线共用的
     * @param pSIFMsg 存储SIF帧缓冲区指针，该缓冲区不能小于64，否则可能会出现缓冲区溢出导致程序异常闪退
     * @return 成功获取到的SIF消息帧数
     * @retval <0 函数执行失败
     */
    int WINAPI  SIF_GetMsg(int DevHandle, unsigned char Channel, SIF_MSG* pSIFMsg);

    /**
     * @brief 主机模式获取已发成功发送出去的帧，从机模式获取监控到的帧
     * @param DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
     * @param Channel SIF通道号，0-SIF1，1-SIF2，2-SIF3，3-SIF4，SIF总线在硬件上是跟LIN总线共用的
     * @param pSIFMsg 存储SIF帧缓冲区指针
     * @param BufSize 存储数据的缓存区大小
     * @return 成功获取到的SIF消息帧数
     * @retval <0 函数执行失败
     */
    int WINAPI  SIF_GetMsgWithSize(int DevHandle, unsigned char Channel, SIF_MSG* pSIFMsg, unsigned int BufSize);

    /**
     * @brief  获取SIF起始时间戳，该时间戳可以转换成实际的时间
     * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
     * @param  Channel SIF通道号，0-SIF1，1-SIF2，2-SIF3，3-SIF4
     * @return SIF起始时间戳
     * @retval <0 函数调用失败
     */
    long long WINAPI SIF_GetStartTime(int DevHandle, unsigned char Channel);

    /**
     * @brief  复位时间戳，复位后起始时间戳为当前时间
     * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
     * @param  Channel SIF通道号，0-SIF1，1-SIF2，2-SIF3，3-SIF4
     * @return 函数执行状态
     * @retval <0 函数调用失败
     */
    int WINAPI SIF_ResetStartTime(int DevHandle, unsigned char Channel);

    /**
     * @brief  停止SIF总线功能
     * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
     * @param  Channel SIF通道号，0-SIF1，1-SIF2，2-SIF3，3-SIF4
     * @return 函数执行状态
     * @retval <0 函数调用失败
     */
    int WINAPI  SIF_Stop(int DevHandle, unsigned char Channel);

#ifdef __cplusplus
}
#endif
/** @} USB转SIF*/
#endif
