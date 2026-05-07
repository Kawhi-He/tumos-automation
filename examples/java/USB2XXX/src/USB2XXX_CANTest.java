import com.toomoss.USB2XXX.USB_Device;
import com.toomoss.USB2XXX.USB2CAN;
public class USB2XXX_CANTest {
	  /** 
     * 运行程序之前把CAN1_H接CAN2_H，CAN1_L接CAN2_L. 
     */  
    public static void main(String[] args) {   
        int ret;
        int DevHandle = 0;
        int[] DevHandleArry = new int[20];
        byte CAN1 = 0;
        byte CAN2 = 1;
        boolean state;
        //扫描设备
        ret = USB_Device.INSTANCE.USB_ScanDevice(DevHandleArry);
        if(ret > 0){
        	System.out.println("Device Num = "+ret);
        	DevHandle = DevHandleArry[0];
        }else{
        	System.out.println("No device");
        	return;
        }
        //打开设备
        state = USB_Device.INSTANCE.USB_OpenDevice(DevHandle);
        if(!state){
        	System.out.println("open device error");
        	return;
        }
        //获取设备信息
        USB_Device.DEVICE_INFO DevInfo = new USB_Device.DEVICE_INFO();
        byte[] funcStr = new byte[128];
        state = USB_Device.INSTANCE.DEV_GetDeviceInfo(DevHandle,DevInfo,funcStr);
        if(!state){
        	System.out.println("get device infomation error");
        	return;
        }else{
            try {
            	System.out.println("Firmware Info:");
            	System.out.println("--Name:" + new String(DevInfo.FirmwareName, "UTF-8"));
            	System.out.println("--Build Date:" + new String(DevInfo.BuildDate, "UTF-8"));
            	System.out.println(String.format("--Firmware Version:v%d.%d.%d", (DevInfo.FirmwareVersion >> 24) & 0xFF, (DevInfo.FirmwareVersion >> 16) & 0xFF, DevInfo.FirmwareVersion & 0xFFFF));
            	System.out.println(String.format("--Hardware Version:v%d.%d.%d", (DevInfo.HardwareVersion >> 24) & 0xFF, (DevInfo.HardwareVersion >> 16) & 0xFF, DevInfo.HardwareVersion & 0xFFFF));
            	System.out.println("--Functions:" + new String(funcStr, "UTF-8"));
            } catch (Exception ep) {
                ep.printStackTrace();
            }
        }
        //初始化配置CAN
        USB2CAN.CAN_INIT_CONFIG CANConfig = new USB2CAN.CAN_INIT_CONFIG();
        USB2CAN.INSTANCE.CAN_GetCANSpeedArg(DevHandle, CANConfig, 500000);
        ret = USB2CAN.INSTANCE.CAN_Init(DevHandle,CAN1,CANConfig);
        if(ret != USB2CAN.CAN_SUCCESS){
        	System.out.println("Config CAN1 failed!");
            return;
        }else{
        	System.out.println("Config CAN1 success!");
        }
        ret = USB2CAN.INSTANCE.CAN_Init(DevHandle,CAN2,CANConfig);
        if(ret != USB2CAN.CAN_SUCCESS){
        	System.out.println("Config CAN2 failed!");
            return;
        }else{
        	System.out.println("Config CAN2 success!");
        }
        //配置过滤器，也可以不配置，默认接收所有数据
        USB2CAN.CAN_FILTER_CONFIG CANFilter = new USB2CAN.CAN_FILTER_CONFIG();
        CANFilter.Enable = 1;
        CANFilter.ExtFrame = 0;
        CANFilter.FilterIndex = 0;
        CANFilter.FilterMode = 0;
        CANFilter.MASK_IDE = 0;
        CANFilter.MASK_RTR = 0;
        CANFilter.MASK_Std_Ext = 0;
        ret = USB2CAN.INSTANCE.CAN_Filter_Init(DevHandle,CAN2,CANFilter);
        if(ret != USB2CAN.CAN_SUCCESS){
        	System.out.println("Config CAN2 filter failed!");
            return;
        }else{
        	System.out.println("Config CAN2 filter success!");
        }
        //发送CAN数据
        USB2CAN.CAN_MSG[] CanMsg = (USB2CAN.CAN_MSG[])new USB2CAN.CAN_MSG().toArray(5);
        for(int i=0;i<5;i++){
            CanMsg[i].ExternFlag = 0;
            CanMsg[i].RemoteFlag = 0;
            CanMsg[i].ID = i;
            CanMsg[i].DataLen = 8;
            for(byte j=0;j<CanMsg[i].DataLen;j++){
                CanMsg[i].Data[j] = (byte)(i*0x10+j);
            }
        }
        int SendNum = USB2CAN.INSTANCE.CAN_SendMsg(DevHandle, CAN1, CanMsg, CanMsg.length);
        if (SendNum >= 0) {
        	System.out.println(String.format("Success send frames:%d", SendNum));
        } else {
        	System.out.println("Send CAN data failed!");
        }
        //延时
        try {
            Thread.sleep(100);
        }catch (Exception ep){
            ep.printStackTrace();
        }
        //读取数据
        USB2CAN.CAN_MSG[] CanMsgBuffer = new USB2CAN.CAN_MSG[10];
        int CanNum = USB2CAN.INSTANCE.CAN_GetMsgWithSize(DevHandle,CAN2,CanMsgBuffer,CanMsgBuffer.length);
        if(CanNum > 0){
            System.out.println(String.format("Get CAN CanNum = %d",CanNum));
            for(int i=0;i<CanNum;i++){
                System.out.println(String.format("CanMsg[%d].ID = %d",i,CanMsgBuffer[i].ID));
                System.out.println(String.format("CanMsg[%d].TimeStamp = %d",i,CanMsgBuffer[i].TimeStamp));
                System.out.print(String.format("CanMsg[%d].Data = ",i));
                for(int j=0;j<CanMsgBuffer[i].DataLen;j++){
                    System.out.print(String.format("%02X ",CanMsgBuffer[i].Data[j]));
                }
                System.out.println("");
            }
        }else if(CanNum == 0){
            System.out.println("No CAN data!");
        }else{
            System.out.println("Get CAN data error!");
        }
        //关闭设备
        System.out.println("CAN test success!");
    }
}
