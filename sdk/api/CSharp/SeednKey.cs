using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using System.Runtime.InteropServices;
using USB2XXX;
namespace USB2XXX
{
    class SeednKey
    {
        //SeednKey相关函数定义
        [DllImport("SeednKey.dll",CallingConvention = CallingConvention.Cdecl)]
        public static extern Int32 GenerateKeyEx(byte[] ipSeedArray, UInt32 iSeedArraySize,UInt32 iSecurityLevel,byte[] ipVariant,byte[] iopKeyArray,UInt32 iMaxKeyArraySize,ref UInt32 oActualKeyArraySize);
    }
}
