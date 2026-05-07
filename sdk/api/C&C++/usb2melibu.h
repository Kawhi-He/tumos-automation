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
  *@name 设备工作模式
  *@brief 定义设备的工作模式，该参数在初始化的时候用到
  *@{
 */
#define MELIBU_MASTER      0x01    ///<设备工作在主机模式，可以控制总线收发数据
#define MELIBU_SLAVE       0x00    ///<设备工作在从机模式，可以用于监听总线数据
 /** @} */

 /**
  *@name 帧收发方向定义
  *@brief 帧收发方向定义，该参数在帧方向判断时用到
  *@{
 */
#define MELIBU_TX       0x00    ///<主机发送数据给从机
#define MELIBU_RX       0x01    ///<主机向从机读数据
 /** @} */

 /**
  *@name ID里面包含的数据定义
  *@brief ID包含的数据定义
  *@{
 */
#define MELIBU_ID_RT(ID)    ((ID>>9)&1)
#define MELIBU_ID_FS(ID)    ((ID>>8)&1)
#define MELIBU_ID_SADDR(ID) ((ID>>10)&0xFC)
 /** @} */

 /**
  *@name 帧状态定义
  *@brief 帧状态定义，一个位表示一个状态
  *@{
 */
#define MELIBU_STATUS_NACK   0x01    ///<写无应答(非广播帧)
#define MELIBU_STATUS_RNRES  0x02    ///<读数据无应答
#define MELIBU_STATUS_ECRC   0x04    ///<CRC校验错误
#define MELIBU_STATUS_FERR   0x08    ///<帧异常，实际字节数跟规定的不匹配
#define MELIBU_STATUS_DLEN   0x10    ///<实际数据字节数跟帧头字节数不匹配
#define MELIBU_STATUS_PERR   0x20    ///<P0 P1错误
 /** @} */

 /**
  *@name MELIBU帧结构定义
  *@brief  MELIBU帧类型定义
  */
typedef  struct  _MELIBU_MSG
{
    unsigned char DataLen;          ///<Data域中有效数据字节数
    unsigned char BreakBits;        ///<发送同步间隔宽度，一般为13
    unsigned char Status;           ///<当前帧状态指示，接收时有效，指示帧异常状态
    unsigned char ACKValue;         ///<应答值，发送数据时存储对方应答数据
    unsigned char MsgMode;          ///<0-普通模式，1-扩展模式
    unsigned char TimeStampHigh;    ///<时间戳高位
    unsigned short MsgSendTimes;    ///<当前帧发送次数
    unsigned int  TimeStamp;        ///<接收帧时为时间戳低位，单位为10us，发送数据时为跟下一帧的间隔时间，单位为微秒(us)
    unsigned short ID;              ///<ID值，可以通过调用 @ref MeLiBu_GetID 函数获取
    unsigned short Crc16;           ///<发送数据时不用填，底层会自动计算，接收时代表接收到的CRC值
    unsigned char Data[128];        ///<数据存储数组，里面包含的有效数据字节数由DataLen决定
}MELIBU_MSG;
/** @} */

 /**
  *@name MELIBU调度表信息
  *@brief  MELIBU调度表信息定义
  */
typedef struct _MELIBU_SCH_INFO {
    unsigned int    SchSendTimes;///<调度表发送次数，若为0xFFFFFFFF,表示一直循环发送
    unsigned int    SchSendIndex;///<当前调度表发送次数
    unsigned int    MsgSendIndex;///<当前帧发送次数索引
    unsigned int    AllMsgLen;   ///<调度表里面包含帧数
    unsigned short  MsgIndex;    ///<当前发送帧在调度表里面的索引
    unsigned char   RunFlag;     ///<调度表运行标志
    unsigned char   SaveTxMsg;
}MELIBU_SCH_INFO;
/** @} */

#ifdef __cplusplus
extern "C"
{
#endif

    /**
     * @brief  MELIBU总线初始化，在使用LIN相关函数之前必须先调用该函数
     * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
     * @param  Index MELIBU通道号，0-CAN1，1-CAN2
     * @param  BaudRate MELIBU总线波特率值，单位为bps，最小值为2000，最大值为5000000
     * @param  MasterMode MELIBU工作模式，0-从机，1-主机
     * @param  ResEnable 总线上终端电阻使能设置，0-禁止，1-使能
     * @return 函数执行状态
     * @retval 0 函数调用成功
     * @retval <0 函数调用失败
     */
    int WINAPI  MeLiBu_Init(int DevHandle, unsigned char Index, unsigned int BaudRate, unsigned char MasterMode, unsigned char ResEnable);

    /**
     * @brief  设置接收数据时等待对方响应数据超时时间
     * @param DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
     * @param Index MeLiBu通道号，0-CAN1，1-CAN2
     * @param TimeUs 等待对方响应数据超时时间，单位为us，最大值为65536微秒
     * @return 函数执行状态
     * @retval 0 函数调用成功
     * @retval <0 函数调用失败
     */
    int WINAPI  MeLiBu_SetRevTime(int DevHandle, unsigned char Index, int TimeUs);

    /**
     * @brief 主机模式执行MeLiBu总线调度表，可以使用该函数发送数据，读取从机数据
     * @param DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
     * @param Index MELIBU通道号，0-CAN1，1-CAN2
     * @param pMsg 需要执行的帧数组起始地址
     * @param MsgLen 帧数组里面有效帧数，最大不能超过64
     * @param SendTimes 帧数组里面的帧循环发送次数，若设置为0xFFFFFFFF则表示一直循环发送数据，需要通过调用 @ref MeLiBu_MasterStopSch 函数停止发送
     * @param ReadBackFlag 回读调度表收发帧消息标志，0-不回读，1-需要回读，通过调用 @ref MeLiBu_GetMsg 函数获取
     * @return 函数执行状态
     * @retval 0 函数调用成功
     * @retval <0 函数调用失败
     */
    int WINAPI  MeLiBu_MasterStartSch(int DevHandle, unsigned char Index, MELIBU_MSG* pMsg, unsigned int MsgLen, unsigned int SendTimes, unsigned char ReadBackFlag);

    /**
     * @brief 获取帧缓冲区里面的帧数据，这些数据可能是发送出去的帧数据，也可能是从机模式下监控到的帧数据
     * @param DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
     * @param Index MELIBU通道号，0-CAN1，1-CAN2
     * @param pMsg 需要存储帧数据帧数组起始地址
     * @param BufferSize 存储帧数据的帧数组大小
     * @return 函数执行状态
     * @retval 0 函数调用成功
     * @retval <0 函数调用失败
     */
    int WINAPI  MeLiBu_GetMsg(int DevHandle, unsigned char Index, MELIBU_MSG* pMsg, unsigned int BufferSize);
    
    /**
     * @brief  根据参数自动生成ID数据
     * @param  MsgMode 当前帧模式，0-常规模式，1-增强模式
     * @param  SlaveAddr 从机地址，最大值为0x3F
     * @param  RT 方向选择，0-主机发送数据，从机接收数据，1-主机读取数据，从机发送数据
     * @param  F 功能选择位，设置为0或者1
     * @param  dlc 当前发送或者读取的数据字节数
     * @param  InstrExt 当F为0时，定义为帧类型，最大值为7，若F为1时，该参数无用
     * @return 通过传入的参数生成的ID值
     */
    unsigned short WINAPI MeLiBu_GetID(unsigned char MsgMode, unsigned char SlaveAddr, unsigned char RT, unsigned char F, unsigned char dlc, unsigned char InstrExt);

    /**
     * @brief 停止正在执行的调度表
     * @param DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
     * @param Index MELIBU通道号，0-CAN1，1-CAN2
     * @return 函数执行状态
     * @retval 0 函数调用成功
     * @retval <0 函数调用失败
     */
    int WINAPI  MeLiBu_MasterStopSch(int DevHandle, unsigned char Index);

    /**
     * @brief  停止MELIBU总线，调用该函数后，总线无法再进行数据收发，需要使用总线需要重新调用 @ref MeLiBu_Init 函数
     * @param  DevHandle DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
     * @param  Index MELIBU通道号，0-CAN1，1-CAN2
     * @return 函数执行状态
     * @retval 0 函数调用成功
     * @retval <0 函数调用失败
     */
    int WINAPI  MeLiBu_Stop(int DevHandle, unsigned char Index);

    /**
     * @brief  获取启动MELIBU总线时的起始时间戳，单位为毫秒，可以通过该时间戳转换成实时时间
     * @param  DevHandle DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
     * @param  Index MELIBU通道号，0-CAN1，1-CAN2
     * @return 
     */
    long long WINAPI  MeLiBu_GetStartTime(int DevHandle, unsigned char Index);

    /**
     * @brief  获取当前调度表执行信息，可以通过调用该函数获取帧发送情况
     * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
     * @param  Index LUMIBUS通道号，0-CAN1，1-CAN2
     * @param  pSchRunFlag 调度表运行状态存储指针
     * @param  pSchSendTimes 调度表发送次数存储指针
     * @param  pAllMsgNum 调度表里面总帧数指针
     * @param  pCurrentMsgIndex 调度表当前正在发送的帧索引号指针
     * @return 获取到的时间戳
     */
    int WINAPI  MeLiBu_GetSchInfo(int DevHandle, unsigned char Index, MELIBU_SCH_INFO *pSchInfo);

#ifdef __cplusplus
}
#endif

/** @} USB转MeLiBu*/
#endif


