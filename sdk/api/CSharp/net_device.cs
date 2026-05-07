using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using System.Runtime.InteropServices;

namespace USB2XXX
{
    class NET_DEVICE
    {
       
        //方法定义
        /**
        * @brief  扫描网络中的设备，并返回设备号
        * @param[in]  pGatewayStr 当前网关字符串，例如："192.168.3.1"
        * @param[out]  pDevHandle 设备号存储地址，每个设备返回唯一固定不变的设备号
        * @param	ScanTimeMs 扫描设备时间，单位为毫秒
        * @retval 扫描到的设备数量，若为0，表示没有扫描到设备
        */
        [DllImport("USB2XXX.dll")]
        public static extern Int32 NET_ScanDevice(StringBuilder pGatewayStr, Int32[] pDevHandle,Int32 ScanTimeMs);
        /**
        * @brief  连接已经扫描到的设备
        * @param  DevHandle 设备号，通过 @ref NET_ScanDevice 函数获取
        * @retval 函数执行状态，1-连接设备成功，0-连接设备失败
        */
        [DllImport("USB2XXX.dll")]
        public static extern byte NET_ConnectDevice(Int32 DevHandle);
        /**
        * @brief  断开已经连接的设备
        * @param  DevHandle 设备号，通过 @ref NET_ScanDevice 函数获取
        * @retval 函数执行状态，1-断开设备成功，0-断开设备失败
        */
        [DllImport("USB2XXX.dll")]
        public static extern byte NET_DisconnectDevice(Int32 DevHandle);
    }
}
