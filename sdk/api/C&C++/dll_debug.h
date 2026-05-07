#ifndef __DLL_DEBUG_H_
#define __DLL_DEBUG_H_

#ifdef _WIN32
#include <Windows.h>
#else
#include <unistd.h>
#define WINAPI
#endif
typedef  int (WINAPI* DEBUG_HANDLE)(char* pData);//接收数据回掉函数
#ifdef __cplusplus
extern "C"
{
#endif
	void WINAPI DEBUG_SetHandle(DEBUG_HANDLE pHandle);
	int WINAPI DEBUG_StartLogToFile(char* pLogFileName);
	int WINAPI DEBUG_StopLog(void);
#ifdef __cplusplus
}
#endif
#endif

