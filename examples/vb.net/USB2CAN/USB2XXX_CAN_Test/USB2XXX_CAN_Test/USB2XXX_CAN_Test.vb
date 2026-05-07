Module USB2XXX_CAN_Test
    '执行该程序前请将CAN1_H接CAN2_H，CAN1_L接CAN2_L
    Sub Main()
        Dim ret As Int32
        Dim State As Byte
        Dim CAN1 As Byte = 0
        Dim CAN2 As Byte = 1
        Dim DeviceHandle(20) As UInt32
        ret = USB_ScanDevice(DeviceHandle)
        If ret <= 0 Then
            Console.WriteLine("No device connected")
        End If

        State = USB_OpenDevice(DeviceHandle(0))
        If State Then
            Console.WriteLine("Open device success!")
        End If
        '获取CAN初始化参数
        Dim CANConfig As CAN_INIT_CONFIG
        ret = CAN_GetCANSpeedArg(DeviceHandle(0), CANConfig, 500000)
        If ret <> CAN_SUCCESS Then
            Console.WriteLine("CAN_GetCANSpeedArg faild!ret={0}", ret)
        End If
        '初始化CAN1和CAN2
        ret = CAN_Init(DeviceHandle(0), CAN1, CANConfig)
        If ret <> CAN_SUCCESS Then
            Console.WriteLine("Init CAN1 faild!")
        Else
            Console.WriteLine("Init CAN1 Success!")
        End If
        ret = CAN_Init(DeviceHandle(0), CAN2, CANConfig)
        If ret <> CAN_SUCCESS Then
            Console.WriteLine("Init CAN2 faild!")
        Else
            Console.WriteLine("Init CAN2 Success!")
        End If
        '发送CAN数据
        Dim CanMsg(5) As CAN_MSG
        Dim i As Long
        For i = 0 To CanMsg.Length - 1
            CanMsg(i).ExternFlag = 0
            CanMsg(i).RemoteFlag = 0
            CanMsg(i).ID = i
            CanMsg(i).DataLen = 8
            Dim j As Long
            ReDim CanMsg(i).Data(7)
            For j = 0 To 7
                CanMsg(i).Data(j) = j
            Next j
        Next i

        Dim SendedNum As Long
        SendedNum = CAN_SendMsg(DeviceHandle(0), CAN1, CanMsg, CanMsg.Length)
        If SendedNum >= 0 Then
            Console.WriteLine("Success send frames:" + CStr(SendedNum))
        Else
            Console.WriteLine("Send can msg error!")
        End If

        Threading.Thread.Sleep(10)

        Dim CanMsgBuffer(1024) As CAN_MSG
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

        USB_CloseDevice(DeviceHandle(0))
    End Sub

End Module
