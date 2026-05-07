import com.toomoss.USB2XXX.USB_Device;

import java.io.Console;
import java.nio.charset.StandardCharsets;

import java.nio.file.Path;
import java.nio.file.Paths;

import com.toomoss.USB2XXX.USB2LIN_EX;
import com.toomoss.USB2XXX.ldf_parser;
import com.toomoss.USB2XXX.USB2LIN_EX.LIN_EX_MSG;



public class USB2XXX_LIN_LDF_Parser {
    public static byte[] StringToCByteArray(String str){
        byte[] byteArray = str.getBytes(StandardCharsets.UTF_8);
        byte[] newArray = new byte[byteArray.length + 1];
        System.arraycopy(byteArray, 0, newArray, 0, byteArray.length);     // 复制前半部分
        newArray[byteArray.length] = 0;
        return newArray;
    }
	  /** 
     * Launch the application. 
     */  
    public static void main(String[] args) {   
        int ret;
        int DevHandle = 0;
        int[] DevHandleArry = new int[20];
        boolean state;
        int LIN1 = 0;
        byte isMaster = 1;
        //扫描当前连接的设备
        ret = USB_Device.INSTANCE.USB_ScanDevice(DevHandleArry);
        if(ret > 0){
        	System.out.println("Device Num = "+ret);
        	DevHandle = DevHandleArry[0];
        }else{
        	System.out.println("No device");
        	return;
        }
        //打开当前连接的设备
        state = USB_Device.INSTANCE.USB_OpenDevice(DevHandle);
        if(!state){
        	System.out.println("open device error");
        	return;
        }
        Path path = Paths.get("");  
        String currentDir = path.toAbsolutePath().toString()+"\\USB2XXX\\bin\\example.ldf";
        //解析LDF文件
        byte[] ldfFileName = StringToCByteArray(currentDir);
        System.out.println("LDF File Name = "+currentDir);
        long LDFHandle = ldf_parser.INSTANCE.LDF_ParserFile(DevHandle,LIN1,isMaster, ldfFileName);
        if(LDFHandle == 0){
            System.out.println("解析LDF文件失败!");
            return;
        }
        System.out.println("ProtocolVersion = "+ ldf_parser.INSTANCE.LDF_GetProtocolVersion(LDFHandle));
        System.out.println("LINSpeed = "+ldf_parser.INSTANCE.LDF_GetLINSpeed(LDFHandle));
        byte[] MasterName = new byte[128];
        ldf_parser.INSTANCE.LDF_GetMasterName(LDFHandle, MasterName);
        System.out.println("Master Name = "+new String(MasterName, StandardCharsets.UTF_8));
        int FrameLen = ldf_parser.INSTANCE.LDF_GetFrameQuantity(LDFHandle);
        for (int i = 0;i < FrameLen;i++) {
            byte[] FrameName = new byte[128];
            if (ldf_parser.INSTANCE.LDF_PARSER_OK == ldf_parser.INSTANCE.LDF_GetFrameName(LDFHandle, i, FrameName)) {
                byte[] PublisherName = new byte[128];
                ldf_parser.INSTANCE.LDF_GetFramePublisher(LDFHandle, FrameName, PublisherName);
                if (MasterName==PublisherName)
                {
                    //当前帧为主机发送数据帧
                    System.out.println(String.format("[MW]Frame[%d].Name=%s,Publisher=%s", i, new String(FrameName, StandardCharsets.UTF_8), new String(PublisherName,StandardCharsets.UTF_8)));
                }
                else {
                    //当前帧为主机读数据帧
                    System.out.println(String.format("[MR]Frame[%d].Name=%s,Publisher=%s", i, new String(FrameName, StandardCharsets.UTF_8), new String(PublisherName,StandardCharsets.UTF_8)));
                }
                int SignalNum = ldf_parser.INSTANCE.LDF_GetFrameSignalQuantity(LDFHandle, FrameName);
                for (int j = 0;j < SignalNum;j++) {
                    byte[] SignalName = new byte[128];
                    if (ldf_parser.INSTANCE.LDF_PARSER_OK == ldf_parser.INSTANCE.LDF_GetFrameSignalName(LDFHandle, FrameName, j, SignalName)) {
                        System.out.println(String.format("\tSignal[%d].Name=%s", j, new String(SignalName, StandardCharsets.UTF_8)));
                    }
                }
            }
        }
        //主机读操作，读取从机返回的数据值
        byte[] ValueStr = new byte[128];
        ret = ldf_parser.INSTANCE.LDF_ExeFrameToBus(LDFHandle, StringToCByteArray("ID_DATA"),(byte)1);
        if(ret != ldf_parser.INSTANCE.LDF_PARSER_OK){
            System.out.println("LDF_ExeFrameToBus Error ret="+ret);
        }
        ldf_parser.INSTANCE.LDF_GetSignalValueStr(LDFHandle, StringToCByteArray("ID_DATA"), StringToCByteArray("Supplier_ID"), ValueStr);
        System.out.println("ID_DATA.Supplier_ID="+ new String(ValueStr, StandardCharsets.UTF_8));
        ldf_parser.INSTANCE.LDF_GetSignalValueStr(LDFHandle, StringToCByteArray("ID_DATA"), StringToCByteArray("Machine_ID"), ValueStr);
        System.out.println("ID_DATA.Machine_ID="+ new String(ValueStr, StandardCharsets.UTF_8));
        ldf_parser.INSTANCE.LDF_GetSignalValueStr(LDFHandle, StringToCByteArray("ID_DATA"), StringToCByteArray("Chip_ID"), ValueStr);
        System.out.println("ID_DATA.Chip_ID="+ new String(ValueStr, StandardCharsets.UTF_8));
        //主机写操作，发送数据给从机
        ldf_parser.INSTANCE.LDF_SetSignalValue(LDFHandle, StringToCByteArray("LIN_CONTROL"), StringToCByteArray("Reg_Set_Voltage"), 13.5);
        ldf_parser.INSTANCE.LDF_SetSignalValue(LDFHandle, StringToCByteArray("LIN_CONTROL"), StringToCByteArray("Ramp_Time"), 3);
        ldf_parser.INSTANCE.LDF_SetSignalValue(LDFHandle, StringToCByteArray("LIN_CONTROL"), StringToCByteArray("Cut_Off_Speed"), 4);
        ldf_parser.INSTANCE.LDF_SetSignalValue(LDFHandle, StringToCByteArray("LIN_CONTROL"), StringToCByteArray("Exc_Limitation"), 15.6);
        ldf_parser.INSTANCE.LDF_SetSignalValue(LDFHandle, StringToCByteArray("LIN_CONTROL"), StringToCByteArray("Derat_Shift"), 2);
        ldf_parser.INSTANCE.LDF_SetSignalValue(LDFHandle, StringToCByteArray("LIN_CONTROL"), StringToCByteArray("MM_Request"), 2);
        ldf_parser.INSTANCE.LDF_SetSignalValue(LDFHandle, StringToCByteArray("LIN_CONTROL"), StringToCByteArray("Reg_Blind"), 1);
        //LDF_ExeFrameToBus(LDFHandle, "LIN_CONTROL");
        //执行调度表,调用一次执行一次
        ret = ldf_parser.INSTANCE.LDF_ExeSchToBus(LDFHandle, StringToCByteArray("Nissan"),(byte)1);
        if(ret != ldf_parser.INSTANCE.LDF_PARSER_OK){
            System.out.println("LDF_ExeSchToBus Error ret="+ret);
            return;
        }
        ldf_parser.INSTANCE.LDF_GetSignalValueStr(LDFHandle, StringToCByteArray("LIN_STATE"), StringToCByteArray("MM_State"), ValueStr);
        System.out.println("LIN_STATE.MM_State="+ new String(ValueStr, StandardCharsets.UTF_8));
        ldf_parser.INSTANCE.LDF_GetSignalValueStr(LDFHandle, StringToCByteArray("LIN_STATE"), StringToCByteArray("Exc_Duty_Cycle"), ValueStr);
        System.out.println("LIN_STATE.Exc_Duty_Cycle="+ new String(ValueStr, StandardCharsets.UTF_8));
        ldf_parser.INSTANCE.LDF_GetSignalValueStr(LDFHandle, StringToCByteArray("LIN_STATE"), StringToCByteArray("Exc_Current"), ValueStr);
        System.out.println("LIN_STATE.Exc_Current="+ new String(ValueStr, StandardCharsets.UTF_8));
        ldf_parser.INSTANCE.LDF_GetSignalValueStr(LDFHandle, StringToCByteArray("LIN_STATE"), StringToCByteArray("iStARS_Voltage"), ValueStr);
        System.out.println("LIN_STATE.iStARS_Voltage="+ new String(ValueStr, StandardCharsets.UTF_8));
        //自动执行调度表
        ret = ldf_parser.INSTANCE.LDF_SetSchToTable(LDFHandle, StringToCByteArray("Nissan"), (byte)1);
        if(ret != ldf_parser.INSTANCE.LDF_PARSER_OK){
            System.out.println("LDF_SetSchToTable Error ret="+ret);
            return;
        }
        //循环获取调度表发送出去的帧
        String[] MSGTypeStr = { "UN", "MW", "MR", "SW", "SR", "BK", "SY", "ID", "DT", "CK" };
        String[] CKTypeStr = { "STD", "EXT", "USER", "NONE", "ERROR" };
        int RunTimeMs = 1000;//只运行3秒钟，3秒钟后结束数据获取，可自行修改
        while (RunTimeMs > 0)
        {
            USB2LIN_EX.LIN_EX_MSG[] LINMsg = new USB2LIN_EX.LIN_EX_MSG[1024];//缓冲区尽量大一点，防止益处
            int MsgNum = ldf_parser.INSTANCE.LDF_GetRawMsg(LDFHandle, LINMsg, LINMsg.length);
            for (int i = 0; i < MsgNum; i++)
            {
                System.out.print(String.format("%s SYNC[%02X] PID[%02X] ", MSGTypeStr[LINMsg[i].MsgType], LINMsg[i].Sync, LINMsg[i].PID));
                for (int j = 0; j < LINMsg[i].DataLen; j++)
                {
                    System.out.print(String.format(" 0x%02X", LINMsg[i].Data[j]));
                }
                System.out.println(String.format("[%s][%02X] [%d:%d:%d.%d]", CKTypeStr[LINMsg[i].CheckType], LINMsg[i].Check, (LINMsg[i].Timestamp / 36000000) % 60, (LINMsg[i].Timestamp / 600000) % 60, (LINMsg[i].Timestamp / 10000) % 60, (LINMsg[i].Timestamp / 10) % 1000));
            }
            //延时
            try {
                Thread.sleep(10);//延时10ms
            } catch (InterruptedException e) {
                e.printStackTrace();
            }
            RunTimeMs -= 10;
        }
        //停止调度表
        ldf_parser.INSTANCE.LDF_StopSchTable(LDFHandle);
        System.out.println("LDF_StopSchTable");
        //关闭设备
        USB_Device.INSTANCE.USB_CloseDevice(DevHandle);
    }  
}
