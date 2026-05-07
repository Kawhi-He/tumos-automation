/**
 * @file   hexfile_decode.h
 * @brief  HEX,S19文件解析相关函数
 * @author wdluo(wdluo@toomoss.com)
 * @version 1.0
 * @date 2022-10-10
 * @copyright Copyright (c) 2022 重庆图莫斯电子科技有限公司
 */
#ifndef __HEXFILE_DECODE_H_
#define __HEXFILE_DECODE_H_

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
 *@defgroup HEX及S19文件解析
 * @{
 * @brief HEX,S19文件解析相关函数
*/

/**
 * @brief  文件数据块结构体定义
 */
typedef struct _HEX_FILE_BLOCK
{
    unsigned int  StartAddr;///<数据块起始地址
    unsigned int  DataNum;  ///<数据块字节数
    unsigned char *pData;   ///<数据块数据存储指针
}HEX_FILE_BLOCK,*PHEX_FILE_BLOCK;

/**
 *@name 存储类型定义
 *@brief HEX文件中一个地址单元存储的数据字节数定义
 *@{
*/
#define MEMTYPE_UINT8    1  ///<1个地址单元存储1字节数据
#define MEMTYPE_UINT16   2  ///<1个地址单元存储2字节数据
#define MEMTYPE_UINT32   4  ///<1个地址单元存储4字节数据
/** @} */

#ifdef __cplusplus
extern "C"
{
#endif
/**
 * @brief  读取文件内容到数据缓冲区
 * @param  filename 文件名称，需要包含完整路径，否则在当前程序目录下寻找文件
 * @param  fileBuf 文件内存存储缓冲区，该缓冲区必须大于文件内容，否则可能会导致缓冲区溢出，程序崩溃
 * @return 函数执行状态
 * @retval >=0 读取到的文件内容大小
 * @retval <0 函数调用失败
 */
int WINAPI hexfile_load_file(const char *filename, char *fileBuf);

/**
 * @brief  按照S19文件格式解析文件，然后输出文件块数据信息
 * @param  fileBuf 原始文件内容
 * @param  lenFileBuf 原始文件内容大小
 * @param  pHexFileBlock 文件信息块数组首地址
 * @param  maxBlockNum 文件信息块数组大小
 * @param  memType 数据存储类型
 * @return 函数执行状态
 * @retval >=0 解析到的文件信息块数
 * @retval <0 函数调用失败
 */
int WINAPI hexfile_convert_s19(char *fileBuf, int lenFileBuf, HEX_FILE_BLOCK *pHexFileBlock, int maxBlockNum, char memType);

/**
 * @brief  按照HEX文件格式解析文件，然后输出文件块数据信息
 * @param  fileBuf 原始文件内容
 * @param  lenFileBuf 原始文件内容大小
 * @param  pHexFileBlock 文件信息块数组首地址
 * @param  maxBlockNum 文件信息块数组大小
 * @param  memType 数据存储类型
 * @return 函数执行状态
 * @retval >=0 解析到的文件信息块数
 * @retval <0 函数调用失败
 */
int WINAPI hexfile_convert_ihx(char *fileBuf, int lenFileBuf, HEX_FILE_BLOCK *pHexFileBlock, int maxBlockNum, char memType);

/**
 * @brief  按照TXT文件格式解析文件，然后输出文件块数据信息
 * @param  fileBuf 原始文件内容
 * @param  lenFileBuf 原始文件内容大小
 * @param  pHexFileBlock 文件信息块数组首地址
 * @param  maxBlockNum 文件信息块数组大小
 * @param  memType 数据存储类型
 * @return 函数执行状态
 * @retval >=0 解析到的文件信息块数
 * @retval <0 函数调用失败
 */
int WINAPI hexfile_convert_txt(char *fileBuf, int lenFileBuf, HEX_FILE_BLOCK *pHexFileBlock, int maxBlockNum, char memType);

/**
 * @brief  释放文件块数据
 * @param  pHexFileBlock 文件信息块数组首地址
 * @param  maxBlockNum 解析后有效文件块数
 * @return 函数执行状态
 * @retval =0 解析到的文件信息块数
 * @retval <0 函数调用失败
 */
int WINAPI hexfile_free_data(HEX_FILE_BLOCK *pHexFileBlock, int maxBlockNum);

/**
 * @brief  将文件信息块数据转为连续地址数据文件
 * @param  filename 文件输出名称
 * @param  pHexFileBlock 文件信息块数组首地址
 * @param  maxBlockNum 解析后有效文件块数
 * @param  memType 数据存储类型
 * @param  fillBytes 没有数据的地址空间填充数据
 * @return 函数执行状态
 * @retval =0 解析到的文件信息块数
 * @retval <0 函数调用失败
 */
int WINAPI hexfile_save_image(const char *filename,HEX_FILE_BLOCK *pHexFileBlock, int maxBlockNum, char memType,char fillBytes);

/**
 * @brief  将文件信息块数据转为连续地址数据
 * @param  pOutData 连续地址数据输出缓冲区首地址
 * @param  pHexFileBlock 文件信息块数组首地址
 * @param  maxBlockNum 解析后有效文件块数
 * @param  memType 数据存储类型
 * @param  fillBytes 没有数据的地址空间填充数据
 * @return 函数执行状态
 * @retval =0 解析到的文件信息块数
 * @retval <0 函数调用失败
 */
int WINAPI hexfile_convert_image(char *pOutData,HEX_FILE_BLOCK *pHexFileBlock, int maxBlockNum, char memType,char fillBytes);
#ifdef __cplusplus
}
#endif

/** @} */
#endif
