/**
 * @file   usb2melibu.h
 * @brief  USB转MeLiBu相关函数和数据类型定义
 * @author wdluo(wdluo@toomoss.com)
 * @version 1.0
 * @date 2022-10-05
 * @copyright Copyright (c) 2022 重庆图莫斯电子科技有限公司
 */
#ifndef __USB2MELIBU_H_
#define __USB2MELIBU_H_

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
  *@defgroup USB转MeLiBu
  * @{
  * @brief USB转MeLiBu接口函数和数据类型定义
 */

 /**
  *@name 函数返回错误值宏定义
  *@brief 函数调用出错后返回值定义
  *@{
 */
#define MELIBU_SUCCESS             (0)   ///<函数执行成功
#define MELIBU_ERR_NOT_SUPPORT     (-1)  ///<适配器不支持该函数
#define MELIBU_ERR_USB_WRITE_FAIL  (-2)  ///<USB写数据失败
#define MELIBU_ERR_USB_READ_FAIL   (-3)  ///<USB读数据失败
#define MELIBU_ERR_CMD_FAIL        (-4)  ///<命令执行失败
#define MELIBU_ERR_PARAMETER       (-5)  ///<参数错误
 /** @} */

 /**
  *@name 命令定义
  *@brief 命令值宏定义
  *@{
 */
#define MELIBU_TX   0x00    ///<主机发送数据给从机
#define MELIBU_RX   0x01    ///<主机向从机读数据
 /** @} */

#define MELIBU_STATUS_NACK   0x01    ///<写无应答(非广播帧)
#define MELIBU_STATUS_RNRES  0x02    ///<读数据无应答
#define MELIBU_STATUS_ECRC   0x04    ///<CRC校验错误
#define MELIBU_STATUS_FERR   0x08    ///<帧异常，实际字节数跟规定的不匹配
#define MELIBU_STATUS_DLEN   0x10    ///<实际数据字节数跟帧头字节数不匹配
 /**
  * @brief  MELIBU帧类型定义
  */
typedef  struct  _MELIBU_MSG
{
    unsigned char DataLen;          ///<Data域中有效数据字节数
    unsigned char BreakBits;        ///<发送同步间隔宽度
    unsigned char Status;           ///<当前帧状态指示，比如帧数据异常可以在这里显示
    unsigned char ACKValue;         ///<应答值
    unsigned char MsgMode;          ///<0-普通模式，1-扩展模式
    unsigned char TimeStampHigh;    ///<时间戳高位
    unsigned short MsgSendTimes;    ///<当前帧发送次数
    unsigned int  TimeStamp;        ///<时间戳低位，单位为10us
    unsigned short ID;
    unsigned short Crc16;
    unsigned char Data[128];
}MELIBU_MSG;
/** @} */

#ifdef __cplusplus
extern "C"
{
#endif

    /**
        * @brief  MELIBU总线初始化，在使用LIN相关函数之前必须先调用该函数
        * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
        * @param  Index MELIB通道号，0-CAN1，1-CAN2
        * @param  BaudRate MELIB总线波特率值，单位为bps，最小值为2000，最大值为100000
        * @param  MasterMode MELIB工作模式，0-从机，1-主机
        * @return 函数执行状态
        * @retval 0 函数调用成功
        * @retval <0 函数调用失败
        */
    int WINAPI  MeLiBu_Init(int DevHandle, unsigned char Index, unsigned int BaudRate, unsigned char MasterMode, unsigned char ResEnable);

    int WINAPI  MeLiBu_MasterStartSch(int DevHandle, unsigned char Index, MELIBU_MSG* pMsg, unsigned int MsgLen, unsigned int SendTimes, unsigned char ReadBackFlag);

    int WINAPI  MeLiBu_GetMsg(int DevHandle, unsigned char Index, MELIBU_MSG* pMsg, unsigned int BufferSize);
    
    unsigned short WINAPI MeLiBu_GetID(unsigned char SlaveAddr, unsigned char RT, unsigned char F, unsigned char InstrExt);

    int WINAPI  MeLiBu_MasterStopSch(int DevHandle, unsigned char Index);

    int WINAPI  MeLiBu_Stop(int DevHandle, unsigned char Index);

#ifdef __cplusplus
}
#endif

/** @} USB转MeLiBu*/
#endif


