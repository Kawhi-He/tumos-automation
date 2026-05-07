Module USB2XXX_CANFD_Test
    '开始测试之前，请将CAN1_H接CAN2_H，CAN1_L接CAN2_L
    '若提示找不到USB2XXX.dll文件，请将工程中的USB2XXX.dll和libusb-1.0.dll文件复制到exe文件输出目录下
    Sub Main()
        Dim ret As Int32
        Dim State As Byte
        Dim CAN1 As Byte = 0
        Dim CAN2 As Byte = 1
        Dim DeviceHandle(20) As UInt32

        ret = USB_ScanDevice(DeviceHandle)
        If ret <= 0 Then
            Console.WriteLine("No Device Connected")
        End If

        State = USB_OpenDevice(DeviceHandle(0))
        If State Then
            Console.WriteLine("Open Device Success!")
        End If
        '获取CAN波特率参数和初始化参数
        Dim CANFDConfig As CANFD_INIT_CONFIG
        ret = CANFD_GetCANSpeedArg(DeviceHandle(0), CANFDConfig, 500000, 2000000)
        If ret <> CANFD_SUCCESS Then
            Console.WriteLine("CANFD_GetCANSpeedArg Faild!ret={0}", ret)
        End If
        '初始化配置CAN
        ret = CANFD_Init(DeviceHandle(0), CAN1, CANFDConfig)
        If ret <> CANFD_SUCCESS Then
            Console.WriteLine("Init CAN1 Faild!")
        Else
            Console.WriteLine("Init CAN1 Success!")
        End If
        ret = CANFD_Init(DeviceHandle(0), CAN2, CANFDConfig)
        If ret <> CANFD_SUCCESS Then
            Console.WriteLine("Init CAN2 Faild!")
        Else
            Console.WriteLine("Init CAN2 Success!")
        End If
        '发送普通CAN数据帧
        Dim CanMsg(5) As CANFD_MSG
        Dim i As Long
        For i = 0 To CanMsg.Length - 1
            CanMsg(i).ID = i
            CanMsg(i).DLC = 8
            CanMsg(i).Flags = 0 '0-发送普通CAN帧，4-发送CANFD帧，5-发送CANFD加速帧
            Dim j As Long
            ReDim CanMsg(i).Data(63)
            For j = 0 To 7
                CanMsg(i).Data(j) = j
            Next j
        Next i

        Dim SendedNum As Long
        SendedNum = CANFD_SendMsg(DeviceHandle(0), CAN1, CanMsg, CanMsg.Length)
        If SendedNum >= 0 Then
            Console.WriteLine("CAN1 Success Send Frames:" + CStr(SendedNum))
        Else
            Console.WriteLine("CAN1 Send can msg error!")
        End If

        Threading.Thread.Sleep(10)
        '发送数据
        Dim CanMsgBuffer(1024) As CANFD_MSG
        Dim GetCanNum As Long
        GetCanNum = CANFD_GetMsg(DeviceHandle(0), CAN2, CanMsgBuffer, CanMsgBuffer.Length)
        Console.WriteLine("CAN2 Get frames:" + CStr(GetCanNum))
        For i = 0 To (GetCanNum - 1)
            Console.WriteLine("")
            Console.WriteLine("CanMsg[" + CStr(i) + "].Flags = " + CanMsgBuffer(i).Flags.ToString("X"))
            Console.WriteLine("CanMsg[" + CStr(i) + "].ID = " + CStr(CanMsgBuffer(i).ID.ToString("X8")))
            Console.Write("CanMsg[" + CStr(i) + "].Data = ")
            For j = 0 To (CanMsgBuffer(i).DLC - 1)
                Console.Write(CStr(CanMsgBuffer(i).Data(j).ToString("X2")) + " ")
            Next j
            Console.WriteLine("")
        Next i
        '发送CANFD数据帧
        For i = 0 To CanMsg.Length - 1
            CanMsg(i).ID = i
            CanMsg(i).DLC = 16
            CanMsg(i).Flags = CANFD_MSG_FLAG_FDF
            CanMsg(i).TimeStamp = 0
            Dim j As Long
            ReDim CanMsg(i).Data(63)
            For j = 0 To 15
                CanMsg(i).Data(j) = j
            Next j
        Next i
        SendedNum = CANFD_SendMsgWithTime(DeviceHandle(0), CAN1, CanMsg, CanMsg.Length)
        If SendedNum >= 0 Then
            Console.WriteLine("CAN1 Success Send Frames:" + CStr(SendedNum))
        Else
            Console.WriteLine("CAN1 Send can msg error!")
        End If
        Threading.Thread.Sleep(10)
        GetCanNum = CANFD_GetMsg(DeviceHandle(0), CAN2, CanMsgBuffer, CanMsgBuffer.Length)
        Console.WriteLine("CAN2 Get frames:" + CStr(GetCanNum))
        For i = 0 To (GetCanNum - 1)
            Console.WriteLine("")
            Console.WriteLine("CanMsg[" + CStr(i) + "].Flags = " + CanMsgBuffer(i).Flags.ToString("X"))
            Console.WriteLine("CanMsg[" + CStr(i) + "].ID = " + CStr(CanMsgBuffer(i).ID.ToString("X8")))
            Console.Write("CanMsg[" + CStr(i) + "].Data = ")
            For j = 0 To (CanMsgBuffer(i).DLC - 1)
                Console.Write(CStr(CanMsgBuffer(i).Data(j).ToString("X2")) + " ")
            Next j
            Console.WriteLine("")
        Next i
        '发送CANFD加速数据帧
        For i = 0 To CanMsg.Length - 1
            CanMsg(i).ID = i
            CanMsg(i).DLC = 32
            CanMsg(i).Flags = CANFD_MSG_FLAG_FDF Or CANFD_MSG_FLAG_BRS
            Dim j As Long
            ReDim CanMsg(i).Data(63)
            For j = 0 To 31
                CanMsg(i).Data(j) = j
            Next j
        Next i
        SendedNum = CANFD_SendMsg(DeviceHandle(0), CAN1, CanMsg, CanMsg.Length)
        If SendedNum >= 0 Then
            Console.WriteLine("CAN1 Success Send Frames:" + CStr(SendedNum))
        Else
            Console.WriteLine("CAN1 Send can msg error!")
        End If
        Threading.Thread.Sleep(10)
        GetCanNum = CANFD_GetMsg(DeviceHandle(0), CAN2, CanMsgBuffer, CanMsgBuffer.Length)
        Console.WriteLine("CAN2 Get frames:" + CStr(GetCanNum))
        For i = 0 To (GetCanNum - 1)
            Console.WriteLine("")
            Console.WriteLine("CanMsg[" + CStr(i) + "].Flags = " + CanMsgBuffer(i).Flags.ToString("X"))
            Console.WriteLine("CanMsg[" + CStr(i) + "].ID = " + CStr(CanMsgBuffer(i).ID.ToString("X8")))
            Console.Write("CanMsg[" + CStr(i) + "].Data = ")
            For j = 0 To (CanMsgBuffer(i).DLC - 1)
                Console.Write(CStr(CanMsgBuffer(i).Data(j).ToString("X2")) + " ")
            Next j
            Console.WriteLine("")
        Next i
    End Sub

End Module
