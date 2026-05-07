package com.toomoss.USB2XXX;

import java.util.Arrays;
import java.util.List;

import com.sun.jna.Library;
import com.sun.jna.Native;
import com.sun.jna.Structure;

public interface USB2CANFD extends Library {
	USB2CANFD INSTANCE  = (USB2CANFD)Native.loadLibrary("USB2XXX",USB2CANFD.class); 
	
    //0.函数返回错误代码定义
    public static int CANFD_SUCCESS           =(0);   //函数执行成功
    public static int CANFD_ERR_NOT_SUPPORT   =(-1);  //适配器不支持该函数
    public static int CANFD_ERR_USB_WRITE_FAIL=(-2);  //USB写数据失败
    public static int CANFD_ERR_USB_READ_FAIL =(-3);  //USB读数据失败
    public static int CANFD_ERR_CMD_FAIL      =(-4);  //命令执行失败
    //CANFD_MSG.ID定义
    public static int CANFD_MSG_FLAG_RTR      =0x40000000;
    public static int CANFD_MSG_FLAG_IDE      =0x80000000;
    public static int CANFD_MSG_FLAG_ID_MASK  =0x1FFFFFFF;
    //CANFD_MSG.Flags定义
    public static int CANFD_MSG_FLAG_BRS      =(0x01);  //CANFD加速帧标志
    public static int CANFD_MSG_FLAG_ESI      =(0x02);
    public static int CANFD_MSG_FLAG_FDF      =(0x04);  //CANFD帧标志
    public static int CANFD_MSG_FLAG_TXD      =(0x80);
    //CANFD_DIAGNOSTIC.Flags定义
    public static int CANFD_DIAGNOSTIC_FLAG_NBIT0_ERR     =(0x0001);//在发送报文（或应答位、主动错误标志或过载标志）期间，器件要发送显性电平（逻辑值为0的数据或标识符位），但监视的总线值为隐性。
    public static int CANFD_DIAGNOSTIC_FLAG_NBIT1_ERR     =(0x0002);//在发送报文（仲裁字段除外）期间，器件要发送隐性电平（逻辑值为1的位），但监视到的总线值为显性。
    public static int CANFD_DIAGNOSTIC_FLAG_NACK_ERR      =(0x0004);//发送报文未应答。
    public static int CANFD_DIAGNOSTIC_FLAG_NFORM_ERR     =(0x0008);//接收报文的固定格式部分格式错误。
    public static int CANFD_DIAGNOSTIC_FLAG_NSTUFF_ERR    =(0x0010);//在接收报文的一部分中，序列中包含了5个以上相等位，而报文中不允许出现这种序列。
    public static int CANFD_DIAGNOSTIC_FLAG_NCRC_ERR      =(0x0020);//接收的报文的CRC校验和不正确。输入报文的CRC与通过接收到的数据计算得到的CRC不匹配。
    public static int CANFD_DIAGNOSTIC_FLAG_TXBO_ERR      =(0x0080);//器件进入离线状态（且自动恢复）。
    public static int CANFD_DIAGNOSTIC_FLAG_DBIT0_ERR     =(0x0100);//见NBIT0_ERR
    public static int CANFD_DIAGNOSTIC_FLAG_DBIT1_ERR     =(0x0200);//见NBIT1_ERR
    public static int CANFD_DIAGNOSTIC_FLAG_DFORM_ERR     =(0x0800);//见NFORM_ERR
    public static int CANFD_DIAGNOSTIC_FLAG_DSTUFF_ERR    =(0x1000);//见NSTUFF_ERR
    public static int CANFD_DIAGNOSTIC_FLAG_DCRC_ERR      =(0x2000);//见NCRC_ERR
    public static int CANFD_DIAGNOSTIC_FLAG_ESI_ERR       =(0x4000);//接收的CAN FD报文的ESI标志置1
    public static int CANFD_DIAGNOSTIC_FLAG_DLC_MISMATCH  =(0x8000);//DLC不匹配,在发送或接收期间，指定的DLC大于FIFO元素的PLSIZE
    //CANFD_BUS_ERROR.Flags定义
    public static int CANFD_BUS_ERROR_FLAG_TX_RX_WARNING   =(0x01);
    public static int CANFD_BUS_ERROR_FLAG_RX_WARNING      =(0x02);
    public static int CANFD_BUS_ERROR_FLAG_TX_WARNING      =(0x04);
    public static int CANFD_BUS_ERROR_FLAG_RX_BUS_PASSIVE  =(0x08);
    public static int CANFD_BUS_ERROR_FLAG_TX_BUS_PASSIVE  =(0x10);
    public static int CANFD_BUS_ERROR_FLAG_TX_BUS_OFF      =(0x20);
    //1.CAN信息帧的数据类型定义
	public class CANFD_MSG  extends Structure{
	    public static class ByReference extends CANFD_MSG implements Structure.ByReference {}  
	    public static class ByValue extends CANFD_MSG implements Structure.ByValue {}

		@Override
		protected List getFieldOrder() {
			return Arrays.asList(new String[]{"ID","DLC","Flags","__Res0","TimeStampHigh","TimeStamp","Data"});
		}

        public int  ID;			//报文ID,bit[30]-RTR,bit[31]-IDE,bit[28..0]-ID
        public byte DLC;		//数据字节长度，可设置为-0,1,2,3,4,5,6,7,8,12,16,20,24,32,48,64
        public byte Flags;		//bit[0]-BRS,bit[1]-ESI,bit[2]-FDF,bit[6..5]-Channel,bit[7]-RXD
        public byte	__Res0;		//保留
        public byte	TimeStampHigh;	//时间戳高位
        public int	TimeStamp;	//时间戳,单位为10us
        public byte[] Data = new byte[64];	//报文的数据。
        
    }

    //2.初始化CAN的数据类型定义
	public class CANFD_INIT_CONFIG  extends Structure{
	    public static class ByReference extends CANFD_INIT_CONFIG implements Structure.ByReference {}  
	    public static class ByValue extends CANFD_INIT_CONFIG implements Structure.ByValue {}  
	  
		@Override
		protected List getFieldOrder() {
			return Arrays.asList(new String[]{"Mode","ISOCRCEnable","RetrySend","ResEnable","NBT_BRP","NBT_SEG1","NBT_SEG2","NBT_SJW","DBT_BRP","DBT_SEG1","DBT_SEG2","DBT_SJW","__Res0"});
		}
		public byte Mode; //0-正常模式，1-自发自收模式
		public byte ISOCRCEnable;//0-禁止ISO CRC,1-使能ISO CRC
		public byte RetrySend;//0-禁止重发，1-无限制重发
		public byte ResEnable;//0-不接入内部120欧终端电阻，1-接入内部120欧终端电阻
	    //波特率参数可以用TCANLINPro软件里面的波特率计算工具计算
	    //仲裁段波特率参数,波特率=40M/NBT_BRP*(1+NBT_SEG1+NBT_SEG2)
		public byte NBT_BRP;
		public byte NBT_SEG1;
		public byte NBT_SEG2;
		public byte NBT_SJW;
	    //数据段波特率参数,波特率=40M/DBT_BRP*(1+DBT_SEG1+DBT_SEG2)
		public byte DBT_BRP;
		public byte DBT_SEG1;
		public byte DBT_SEG2;
		public byte DBT_SJW;
		public byte[] __Res0 = new byte[8];
    }


    //3.CAN 滤波器设置数据类型定义
	public class CANFD_FILTER_CONFIG  extends Structure{
	    public static class ByReference extends CANFD_FILTER_CONFIG implements Structure.ByReference {}  
	    public static class ByValue extends CANFD_FILTER_CONFIG implements Structure.ByValue {}  
	  
		@Override
		protected List getFieldOrder() {
			return Arrays.asList(new String[]{"Enable","Index","__Res0","__Res1","ID_Accept","ID_Mask"});
		}
		public byte   Enable;   //使能该过滤器，1-使能，0-禁止
		public byte   Index;    //过滤器索引号，取值范围为0到31
		public byte __Res0;
		public byte __Res1;
		public int    ID_Accept;//验收码ID,bit[28..0]为有效ID位，bit[31]为IDE
		public int    ID_Mask;  //屏蔽码，对应bit位若为1，
    }
    //4.CANFD诊断帧信息结构体定义
	public class CANFD_DIAGNOSTIC  extends Structure{
	    public static class ByReference extends CANFD_DIAGNOSTIC implements Structure.ByReference {}  
	    public static class ByValue extends CANFD_DIAGNOSTIC implements Structure.ByValue {}  
	  
		@Override
		protected List getFieldOrder() {
			return Arrays.asList(new String[]{"NREC","NTEC","DREC","DTEC","ErrorFreeMsgCount","Flags"});
		}
		public byte NREC;//标称比特率接收错误计数
		public byte NTEC;//标称比特率发送错误计数
		public byte DREC;//数据比特率接收错误计数
		public byte DTEC;//数据比特率发送错误计数
		public short ErrorFreeMsgCount;//无错误帧计数
		public short Flags;//参考诊断标志定义
    }
    //5.CANFD总线错误信息结构体定义
	public class CANFD_BUS_ERROR  extends Structure{
	    public static class ByReference extends CANFD_BUS_ERROR implements Structure.ByReference {}  
	    public static class ByValue extends CANFD_BUS_ERROR implements Structure.ByValue {}  
	  
		@Override
		protected List getFieldOrder() {
			return Arrays.asList(new String[]{"TEC","REC","Flags","__Res0"});
		}
		public byte TEC;//发送错误计数
		public byte REC;//接收错误计数
		public byte Flags;//参考总线错误标志定义
		public byte __Res0;
    }
	//USB2CANFD函数定义
	/**
	 * @brief  通过波特率值获取具体的波特率参数，调用该函数后还需要调用 @ref CANFD_Init 函数才能设置设备波特率值
	 * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
	 * @param[out]  pCanConfig CANFD初始化结构体，用于存储波特率参数
	 * @param  SpeedBpsNBT CANFD仲裁域波特率，单位为bps，比如500K波特率，则传入500000
	 * @param  SpeedBpsDBT CANFD数据域波特率，CANFD加速帧使用该波特率传输数据
	 * @return 函数执行状态
	 * @retval =0 函数执行成功
	 * @retval <0 函数调用失败
	 */
	int  CANFD_GetCANSpeedArg(int DevHandle, CANFD_INIT_CONFIG pCanConfig,  int SpeedBpsNBT,  int SpeedBpsDBT);

	/**
	 * @brief  初始化CAN总线，使用CAN功能时必须调用
	 * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
	 * @param  CANIndex CAN通道号，0-CAN1，1-CAN2
	 * @param[in]  pCanConfig CAN初始化相关参数，具体可以参考 @ref CAN_INIT_CONFIG
	 * @return 函数执行状态
	 * @retval =0 函数执行成功
	 * @retval <0 函数调用失败
	 */
	int  CANFD_Init(int DevHandle,  byte CANIndex, CANFD_INIT_CONFIG pCanConfig);

	/**
	 * @brief  简易方式初始化CAN总线，若需要自定义波特率参数，需要调用 @ref CANFD_Init 实现
	 * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
	 * @param  CANIndex CAN通道号，0-CAN1，1-CAN2
	 * @param  BaudRateNBTBps CANFD仲裁域波特率，单位为bps，比如500K波特率，则传入500000
	 * @param  BaudRateDBTBps CANFD数据域波特率，CANFD加速帧使用该波特率传输数据
	 * @param  EnResistor 是否接入内部终端电阻，0-不接入，1-接入
	 * @param  ISOCRCEnable CRC校验模式
	 * @return 函数执行状态
	 * @retval =0 函数执行成功
	 * @retval <0 函数调用失败
	 */
	int  CANFD_Init2(int DevHandle,  byte CANIndex, int BaudRateNBTBps, int BaudRateDBTBps,  char EnResistor,  char ISOCRCEnable);
	/**
	 * @brief  启动CAN消息自动读取功能，调用后会在后台自动读取CAN消息并将消息存储在上位机数据缓冲区中，调用该函数可以防止数据丢失
	 * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
	 * @param  CANIndex CAN通道号，0-CAN1，1-CAN2
	 * @return 函数执行状态
	 * @retval =0 函数执行成功
	 * @retval <0 函数调用失败
	 */
	int  CANFD_StartGetMsg(int DevHandle,  byte CANIndex);

	/**
	 * @brief  停止自动接收CAN消息，停止后适配器收到CAN消息后会将消息缓存到适配器内部数据缓冲区，若长时间不去读取数据，则先接收到的数据会被丢失
	 * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
	 * @param  CANIndex CAN通道号，0-CAN1，1-CAN2
	 * @return 函数执行状态
	 * @retval =0 函数执行成功
	 * @retval <0 函数调用失败
	 */
	int  CANFD_StopGetMsg(int DevHandle,  byte CANIndex);

	/**
	 * @brief  发送CAN消息，消息发送完毕后该函数才会返回
	 * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
	 * @param  CANIndex CAN通道号，0-CAN1，1-CAN2
	 * @param[in]  pCanSendMsg CAN消息指针
	 * @param  SendMsgNum 待发送的消息帧数
	 * @return 函数执行状态
	 * @retval =0 CAN消息未发送成功
	 * @retval >0 成功发送消息帧数
	 * @retval <0 函数调用失败
	 */
	int  CANFD_SendMsg(int DevHandle,  byte CANIndex, CANFD_MSG[] pCanSendMsg, int SendMsgNum);

	/**
	 * @brief  以特定帧间隔时间发送CAN消息，消息发送完毕后该函数才会返回
	 * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
	 * @param  CANIndex CAN通道号，0-CAN1，1-CAN2
	 * @param[in]  pCanSendMsg CAN消息指针
	 * @param  SendMsgNum 待发送的消息帧数
	 * @return 函数执行状态
	 * @retval =0 CAN消息未发送成功
	 * @retval >0 成功发送消息帧数
	 * @retval <0 函数调用失败
	 */
	int  CANFD_SendMsgWithTime(int DevHandle,  byte CANIndex, CANFD_MSG[] pCanSendMsg,  int SendMsgNum);
	/**
	 * @brief  发送CAN消息，消息发送完毕或者超时后该函数才会返回
	 * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
	 * @param  CANIndex CAN通道号，0-CAN1，1-CAN2
	 * @param[in]  pCanSendMsg CAN消息指针
	 * @param  SendMsgNum 待发送的消息帧数
	 * @param  TimeoutMs 等待超时时间，单位为ms
	 * @return 函数执行状态
	 * @retval =0 CAN消息未发送成功
	 * @retval >0 成功发送消息帧数
	 * @retval <0 函数调用失败
	 */
	int  CANFD_SendMsgTimeout(int DevHandle,  byte CANIndex, CANFD_MSG[] pCanSendMsg,  int SendMsgNum,  int TimeoutMs);
	/**
	 * @brief  读取接收到的CAN消息
	 * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
	 * @param  CANIndex CAN通道号，0-CAN1，1-CAN2
	 * @param[out]  pCanGetMsg 存储CAN消息数据缓冲区指针
	 * @param  BufferSize 数据缓冲区能存储CAN消息帧数，也就是数据缓冲区容量大小
	 * @return 函数执行状态
	 * @retval =0 未读取到CAN消息
	 * @retval >0 成功读取到的消息帧数
	 * @retval <0 函数调用失败
	 */
	int  CANFD_GetMsg(int DevHandle,  byte CANIndex, CANFD_MSG[] pCanGetMsg,int BufferSize);

	/**
	 * @brief  清空CAN接收数据缓冲区
	 * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
	 * @param  CANIndex CAN通道号，0-CAN1，1-CAN2
	 * @return 函数执行状态
	 * @retval =0 函数执行成功
	 * @retval <0 函数调用失败
	 */
	int  CANFD_ClearMsg(int DevHandle,  byte CANIndex);

	/**
	 * @brief  配置CAN过滤器，通过配置过滤器可以只接收特定ID帧，或者指定ID范围内的帧
	 * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
	 * @param  CANIndex CAN通道号，0-CAN1，1-CAN2
	 * @param[in]  pFilterConfig CAN过滤器参数，具体可以参考 @ref CANFD_FILTER_CONFIG
	 * @param  Len 待配置的过滤器数
	 * @return 函数执行状态
	 * @retval =0 函数执行成功
	 * @retval <0 函数调用失败
	 */
	int  CANFD_SetFilter(int DevHandle,  byte CANIndex, CANFD_FILTER_CONFIG[] pCanFilter, char Len);

	/**
	 * @brief  配置CAN过滤器，通过配置过滤器设置只接收某些帧ID数据
	 * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
	 * @param  CANIndex CAN通道号，0-CAN1，1-CAN2
	 * @param[in]  pIDList 需要接收的ID列表，ID的bit[31]位为扩展帧标志，ID的bit[30]位为远程帧标志
	 * @param  IDListLen 需要接收的ID数量，最大值为32
	 * @return 函数执行状态
	 * @retval =0 函数执行成功
	 * @retval <0 函数调用失败
	 */
	int  CANFD_FilterList_Init(int DevHandle,  byte CANIndex,  int[] pIDList,  char IDListLen);

	/**
	 * @brief  获取CAN总线错误帧信息
	 * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
	 * @param  CANIndex CAN通道号，0-CAN1，1-CAN2
	 * @param  pCanDiagnostic CAN错误信息存储结构体指针，可以参考 @ref CANFD_DIAGNOSTIC
	 * @return 函数执行状态
	 * @retval =0 函数执行成功
	 * @retval <0 函数调用失败
	 */
	int  CANFD_GetDiagnostic(int DevHandle,  byte CANIndex, CANFD_DIAGNOSTIC pCanDiagnostic);

	/**
	 * @brief  获取CAN总线错误帧信息
	 * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
	 * @param  CANIndex CAN通道号，0-CAN1，1-CAN2
	 * @param  pCanBusError CAN错误信息存储结构体指针，可以参考 @ref CANFD_BUS_ERROR
	 * @return 函数执行状态
	 * @retval =0 函数执行成功
	 * @retval <0 函数调用失败
	 */
	int  CANFD_GetBusError(int DevHandle,  byte CANIndex, CANFD_BUS_ERROR pCanBusError);

	/**
	 * @brief  停止CAN总线，调用该函数后，适配器CAN节点将从CAN总线上断开，且无法正常应答其他节点发送的数据
	 * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
	 * @param  CANIndex CAN通道号，0-CAN1，1-CAN2
	 * @return 函数执行状态
	 * @retval =0 函数执行成功
	 * @retval <0 函数调用失败
	 */
	int  CANFD_Stop(int DevHandle,  byte CANIndex);

	/**
	 * @brief  设置CAN调度表数据，调度表模式发送数据可以精确控制帧之间的间隔时间，启动调度表后适配器可以自动发送调度表里面数据
	 * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
	 * @param  CANIndex CAN通道号，0-CAN1，1-CAN2
	 * @param[in]  pCanMsgTab CAN调度表列表指针
	 * @param[in]  pMsgNum 调度表列表中每个调度表包含消息帧数
	 * @param[in]  pSendTimes 每个调度表里面帧发送次数，若为0xFFFF，则循环发送，通过调用 @ref CANFD_StopSchedule 函数停止发送
	 * @param  MsgTabNum 调度表数
	 * @return 函数执行状态
	 * @retval =0 函数执行成功
	 * @retval <0 函数调用失败
	 */
	int  CANFD_SetSchedule(int DevHandle,  byte CANIndex, CANFD_MSG[] pCanMsgTab, byte[] pMsgNum, short[] pSendTimes, char MsgTabNum);
	
	/**
	 * @brief  启动CAN调度表
	* @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
	* @param  CANIndex CAN通道号，0-CAN1，1-CAN2
	* @param  MsgTabIndex CAN调度表索引号
	* @param  TimePrecMs 调度表时间精度，比如调度表里面最小帧周期为10ms，那么就建议设置为10
	* @param  OrderSend 该调度表里面帧发送模式，0-并行发送，1-顺序发送
	* @return 函数执行状态
	* @retval =0 函数执行成功
	* @retval <0 函数调用失败
	*/
	int  CANFD_StartSchedule(int DevHandle,  byte CANIndex,  char MsgTabIndex, char TimePrecMs, char OrderSend);

	/**
	 * @brief  更新调度表
	 * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
	 * @param  CANIndex CAN通道号，0-CAN1，1-CAN2
	 * @param  MsgTabIndex CAN调度表索引号
	 * @param  MsgIndex 开始更新帧起始索引，若起始索引大于调度表帧数，则将帧添加到调度表后面
	 * @param[in]  pCanMsg 需要更新的CAN帧指针
	 * @param  MsgNum pCanMsgTab里面包含的有效帧数
	 * @return 函数执行状态
	 * @retval =0 函数执行成功
	 * @retval <0 函数调用失败
	 */
	int  CANFD_UpdateSchedule(int DevHandle,  byte CANIndex,  char MsgTabIndex,  char MsgIndex, CANFD_MSG[] pCanMsg,  char MsgNum);

	/**
	 * @brief  停止执行CAN调度表
	 * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
	 * @param  CANIndex CAN通道号，0-CAN1，1-CAN2
	 * @return 函数执行状态
	 * @retval =0 函数执行成功
	 * @retval <0 函数调用失败
	 */
	int  CANFD_StopSchedule(int DevHandle,  byte CANIndex);

	/**
	 * @brief  设置CAN中继状态
	 * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
	 * @param  RelayState CAN中继状态\n 
	 * @ref CAN_RELAY_NONE 关闭中继功能\n
	 * @ref CAN_RELAY_CAN1TO2 CAN1-->CAN2 CAN1收到数据后通过CAN2转发出去\n
	 * @ref CAN_RELAY_CAN2TO1 CAN2-->CAN1 CAN2收到数据后通过CAN1转发出去\n
	 * @ref CAN_RELAY_CANALL CAN1<->CAN2 CAN1收到数据后通过CAN2转发出去,CAN2收到数据后通过CAN1转发出去\n
	 * @ref CAN_RELAY_ONLINE 根据中继数据进行在线转换，需要调用 @ref CANFD_SetRelayData 函数设置中继数据
	 * @return 函数执行状态
	 * @retval =0 函数执行成功
	 * @retval <0 函数调用失败
	 */
	int  CANFD_SetRelay(int DevHandle,  char RelayState);

	/**
	 * @brief  设置CAN中继规则数据，调用该函数之前得确保两通道CAN都已经成功初始化
	 * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
	 * @param[in]  pCANRelayHead 中继规则头指针
	 * @param[in]  pCANRelayData 中继规则数据指针
	 * @return 函数执行状态
	 * @retval =0 函数执行成功
	 * @retval <0 函数调用失败
	 */
	//int  CANFD_SetRelayData(int DevHandle, CAN_RELAY_HEAD pCANRelayHead, CAN_RELAY_DATA pCANRelayData);

	/**
	 * @brief  读取CAN中继数据
	 * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
	 * @param[out]  pCANRelayHead 中继数据头指针
	 * @param[out]  pCANRelayData 中继数据指针
	 * @return 函数执行状态
	 * @retval >=0 获取到的CAN中继数据帧数
	 * @retval <0 函数调用失败
	 */
	//int  CANFD_GetRelayData(int DevHandle, CAN_RELAY_HEAD pCANRelayHead, CAN_RELAY_DATA pCANRelayData);

	/**
	 * @brief  获取消息发送耗时时间，该值为理论值，实际值可能会大一些
	 * @param[in]  pMsg CANFD消息指针
	 * @param  SpeedBpsNBT 仲裁域波特率，单位为Hz
	 * @param  SpeedBpsDBT 数据域波特率，单位为Hz
	 * @param  CANFDISO CANFD校验标准，0-non-ISO标准，1-CANFD标准
	 * @return 该帧发送耗时时间
	 * @retval 发送该帧耗时时间，单位为us
	 */
	int  CANFD_GetMsgSendTimeUs(CANFD_MSG[] pMsg, int SpeedBpsNBT, int SpeedBpsDBT,  char CANFDISO);

	/**
	 * @brief  获取CAN起始时间戳，该时间戳可以转换成实际的时间
	 * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
	 * @param  CANIndex CAN通道号，0-CAN1，1-CAN2
	 * @return CAN起始时间戳
	 * @retval <0 函数调用失败
	 */
	long CANFD_GetStartTime(int DevHandle,  byte CANIndex);

	/**
	 * @brief  复位时间戳，复位后起始时间戳为当前时间
	 * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
	 * @param  CANIndex CAN通道号，0-CAN1，1-CAN2
	 * @return 函数执行状态
	 * @retval <0 函数调用失败
	 */
	int  CANFD_ResetStartTime(int DevHandle,  byte CANIndex);

	/**
	 * @brief  设置数据起始时间戳，主要用于将数据时间戳转换成实时时间用
	 * @param  DevHandle 设备号，通过调用 @ref USB_ScanDevice 获取
	 * @param  CANIndex CAN通道号，0-CAN1，1-CAN2
	 * @param  StartTimeMs 开始记录数据的起始时间戳，该时间戳为实时时间戳
	 * @return 函数执行状态
	 * @retval <0 函数调用失败
	 */
	int  CANFD_SetStartTime(int DevHandle,  byte CANIndex, long StartTimeMs);
}
