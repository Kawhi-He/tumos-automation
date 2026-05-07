Module USB2XXX_SENT_SlaveTest

    Sub Main()
        Dim ret As Int32
        Dim State As Byte
        Dim DeviceHandle(20) As UInt32
        Dim SentIndex As Byte
        Dim DevIndex As Byte
        SentIndex = 0
        DevIndex = 0
        '扫描当前连接到电脑的LIN适配器
        ret = USB_ScanDevice(DeviceHandle)
        If ret <= 0 Then
            Console.WriteLine("No device connected")
        End If
        '打开设备
        State = USB_OpenDevice(DeviceHandle(DevIndex))
        If State Then
            Console.WriteLine("Open device success!")
        Else
            Console.WriteLine("Open device failed!")
            Return
        End If
        '初始化SENT，配置为从机模式
        Dim SentConfig As SENT_CONFIG
        SentConfig.MasterMode = SENT_SLAVE
        SentConfig.NibbleNum = 6
        SentConfig.TicksTimeUs = 3
        SentConfig.IdleLevel = SENT_IDLE_HIGH
        SentConfig.LowTicks = 5
        SentConfig.PausePulseTicks = 1
        ret = SENT_Init(DeviceHandle(DevIndex), SentIndex, SentConfig)
        If ret <> SENT_SUCCESS Then
            Console.WriteLine("Config Device faild!")
            Return
        Else
            Console.WriteLine("Config Device success!")
        End If
        '循环读取从机接收到的数据
        For t = 0 To 100
            Dim SentData(1024) As SENT_MSG
            ret = SENT_GetMsgWithSize(DeviceHandle(DevIndex), SentIndex, SentData, SentData.Length)
            If ret < SENT_SUCCESS Then
                Console.WriteLine("SENT Slave Read Data Error!")
                Return
            ElseIf ret > 0 Then
                For i = 0 To ret - 1
                    Console.Write("Status = 0x{0:X2} MsgType = {1} Data = ", SentData(i).Status And &HF, SentData(i).MsgType)
                    Dim DataLen As Integer = SentData(i).Status >> 4
                    If DataLen > 0 Then
                        Dim j As Int32
                        For j = 0 To DataLen - 1
                            Console.Write("{0:X2} ", SentData(i).Data(j))
                        Next j
                    End If
                    Console.WriteLine("")
                Next i
            Else
                'Console.WriteLine("SENT Slave read no data!")
                '延时
                Threading.Thread.Sleep(100)
            End If
        Next
        '停止SENT接收
        SENT_Stop(DeviceHandle(DevIndex), SentIndex)
    End Sub

End Module
