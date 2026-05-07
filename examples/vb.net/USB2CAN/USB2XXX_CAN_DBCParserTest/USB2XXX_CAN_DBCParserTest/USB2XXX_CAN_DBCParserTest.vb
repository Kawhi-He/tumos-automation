Module USB2XXX_CAN_DBCParserTest
    '运行该程序之前，需要将CAN1_H和CAN2_H短接，CAN1_L和CAN2_L短接
    Sub Main()
        Dim ret As Int32
        Dim State As Byte
        Dim CAN1 As Byte = 0
        Dim CAN2 As Byte = 1
        Dim DeviceHandle(20) As UInt32
        '扫描设备
        ret = USB_ScanDevice(DeviceHandle)
        If ret <= 0 Then
            Console.WriteLine("No device connected!")
        Else
            Console.WriteLine("Have {0} device connected", ret)
        End If
        '打开设备
        State = USB_OpenDevice(DeviceHandle(0))
        If State Then
            Console.WriteLine("Open device success!")
        End If
        '初始化设备
        If ((DeviceHandle(0) And &HF0000000) = &H50000000) Then
            Dim CANFDConfig As CANFD_INIT_CONFIG
            ret = CANFD_GetCANSpeedArg(DeviceHandle(0), CANFDConfig, 500000, 2000000)
            If ret <> CANFD_SUCCESS Then
                Console.WriteLine("Get CANSpeedArg faild!")
                Return
            End If
            ret = CANFD_Init(DeviceHandle(0), CAN1, CANFDConfig)
            If ret <> CANFD_SUCCESS Then
                Console.WriteLine("Init CAN1 faild!")
                Return
            Else
                Console.WriteLine("Init CAN1 Success!")
            End If
            ret = CANFD_Init(DeviceHandle(0), CAN2, CANFDConfig)
            If ret <> CANFD_SUCCESS Then
                Console.WriteLine("Init CAN2 faild!")
                Return
            Else
                Console.WriteLine("Init CAN2 Success!")
            End If
        Else
            Dim CANConfig As CAN_INIT_CONFIG
            ret = CAN_GetCANSpeedArg(DeviceHandle(0), CANConfig, 500000)
            If ret <> CANFD_SUCCESS Then
                Console.WriteLine("Get CANSpeedArg faild!")
                Return
            End If
            ret = CAN_Init(DeviceHandle(0), CAN1, CANConfig)
            If ret <> CANFD_SUCCESS Then
                Console.WriteLine("Init CAN1 faild!")
                Return
            Else
                Console.WriteLine("Init CAN1 Success!")
            End If
            ret = CAN_Init(DeviceHandle(0), CAN2, CANConfig)
            If ret <> CANFD_SUCCESS Then
                Console.WriteLine("Init CAN2 faild!")
                Return
            Else
                Console.WriteLine("Init CAN2 Success!")
            End If
        End If
        '解析DBC文件
        Dim DBCHandle As UInt64 = DBC_ParserFile(DeviceHandle(0), "Common_DBC.dbc")
        If DBCHandle = 0 Then
            Console.WriteLine("DBC Parser File faild!")
            Return
        Else
            Console.WriteLine("DBC Parser File Success!")
        End If
        '设置信号值并发送数据
        If ((DeviceHandle(0) And &HF0000000) = &H50000000) Then
            Dim CANFDMsg(0) As CANFD_MSG
            '设置信号值
            ret = DBC_SetSignalValue(DBCHandle, "msg_moto_speed", "moto_speed", 2412)
            If ret <> CANFD_SUCCESS Then
                Console.WriteLine("DBC_SetSignalValue Faild {0}!", ret)
                Return
            End If
            '把信号值同步到CAN消息里面
            ret = DBC_SyncValueToCANFDMsg(DBCHandle, "msg_moto_speed", CANFDMsg)
            If ret <> CANFD_SUCCESS Then
                Console.WriteLine("DBC_SyncValueToCANFDMsg Faild {0}!", ret)
                Return
            End If
            '发送CAN消息到总线
            ret = CANFD_SendMsg(DeviceHandle(0), CAN1, CANFDMsg, CANFDMsg.Length)
            If ret <> CANFDMsg.Length Then
                Console.WriteLine("CANFD_SendMsg Faild {0}!", ret)
                Return
            End If
            System.Threading.Thread.Sleep(10)
            '读取CAN总线数据
            Dim CanMsgBuffer(1000) As CANFD_MSG
            Dim GetCanNum As Long
            GetCanNum = CANFD_GetMsg(DeviceHandle(0), CAN2, CanMsgBuffer, CanMsgBuffer.Length)
            Console.WriteLine("Success Get frames:" + CStr(GetCanNum))
            For i = 0 To (GetCanNum - 1)
                Console.WriteLine("")
                Console.WriteLine("CanMsg[" + CStr(i) + "].ID = " + CStr(CanMsgBuffer(i).ID.ToString("X8")))
                Console.Write("CanMsg[" + CStr(i) + "].Data = ")
                For j = 0 To (CanMsgBuffer(i).DLC - 1)
                    Console.Write(CStr(CanMsgBuffer(i).Data(j).ToString("X2")) + " ")
                Next j
                Console.WriteLine("")
            Next i
            '将读到的CAN数据同步到DBC解析器
            DBC_SyncCANFDMsgToValue(DBCHandle, CanMsgBuffer, GetCanNum)
            '获取信号值
            Dim SignalValue As Double
            ret = DBC_GetSignalValue(DBCHandle, "msg_moto_speed", "moto_speed", SignalValue)
            If ret <> CANFD_SUCCESS Then
                Console.WriteLine("DBC_GetSignalValue Faild {0}!", ret)
                Return
            Else
                Console.WriteLine("moto_speed = {0}", SignalValue)
            End If
            '获取信号值字符串
            Dim SignalValueStr As String
            ret = DBC_GetSignalValue(DBCHandle, "msg_moto_speed", "moto_speed", SignalValueStr)
            If ret <> CANFD_SUCCESS Then
                Console.WriteLine("DBC_GetSignalValueStr Faild {0}!", ret)
                Return
            Else
                Console.WriteLine("moto_speed = {0}", SignalValueStr)
            End If
        Else
            Dim CANMsg(0) As CAN_MSG
            '设置信号值
            ret = DBC_SetSignalValue(DBCHandle, "msg_moto_speed", "moto_speed", 2412)
            If ret <> CAN_SUCCESS Then
                Console.WriteLine("DBC_SetSignalValue Faild {0}!", ret)
                Return
            End If
            '把信号值同步到CAN消息里面
            ret = DBC_SyncValueToCANMsg(DBCHandle, "msg_moto_speed", CANMsg)
            If ret <> CAN_SUCCESS Then
                Console.WriteLine("DBC_SyncValueToCANMsg Faild {0}!", ret)
                Return
            End If
            '发送CAN消息到总线
            ret = CAN_SendMsg(DeviceHandle(0), CAN1, CANMsg, CANMsg.Length)
            If ret <> CANMsg.Length Then
                Console.WriteLine("CAN_SendMsg Faild {0}!", ret)
                Return
            End If
            System.Threading.Thread.Sleep(10)
            '读取CAN总线数据
            Dim CanMsgBuffer(1000) As CAN_MSG
            Dim GetCanNum As Long
            GetCanNum = CAN_GetMsgWithSize(DeviceHandle(0), CAN2, CanMsgBuffer, CanMsgBuffer.Length)
            Console.WriteLine("Success Get frames:" + CStr(GetCanNum))
            For i = 0 To (GetCanNum - 1)
                Console.WriteLine("")
                Console.WriteLine("CanMsg[" + CStr(i) + "].ID = " + CStr(CanMsgBuffer(i).ID.ToString("X8")))
                Console.Write("CanMsg[" + CStr(i) + "].Data = ")
                For j = 0 To (CanMsgBuffer(i).DataLen - 1)
                    Console.Write(CStr(CanMsgBuffer(i).Data(j).ToString("X2")) + " ")
                Next j
                Console.WriteLine("")
            Next i
            '将读到的CAN数据同步到DBC解析器
            DBC_SyncCANMsgToValue(DBCHandle, CanMsgBuffer, GetCanNum)
            '获取信号值
            Dim SignalValue As Double
            ret = DBC_GetSignalValue(DBCHandle, "msg_moto_speed", "moto_speed", SignalValue)
            If ret <> CAN_SUCCESS Then
                Console.WriteLine("DBC_GetSignalValue Faild {0}!", ret)
                Return
            Else
                Console.WriteLine("moto_speed = {0}", SignalValue)
            End If
            '获取信号值字符串
            Dim SignalValueStr As String
            ret = DBC_GetSignalValue(DBCHandle, "msg_moto_speed", "moto_speed", SignalValueStr)
            If ret <> CAN_SUCCESS Then
                Console.WriteLine("DBC_GetSignalValueStr Faild {0}!", ret)
                Return
            Else
                Console.WriteLine("moto_speed = {0}", SignalValueStr)
            End If
        End If
    End Sub

End Module
