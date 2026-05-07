# 雷达测试脚本说明文档

本文档详细说明了 `radar_test_scripts` 文件夹下各个测试脚本的运行环境、前提条件、配置方法以及测试逻辑。

---

## 通用前提条件

### 硬件设备
- **USB2XXX LIN 设备**：用于通过 USB 接口与雷达进行 LIN 总线通信
- **ITECH IT6121B 程控电源**（仅 `External_Power_On_Off_Startup_Test.py`、`Long_Duration_Voltage_Fluctuation_Test.py`、`No_Target_Enable_Power_On_Off_Test.py`、`Long_Term_Monitor_Foot_Kick_Signal.py` 需要）：用于控制雷达电源
- **Windows 操作系统**：脚本在 Windows 环境下开发测试

### 软件依赖
- **Python 3.x**：建议使用 Python 3.8 或更高版本
- **USB2XXX 驱动**：已正确安装 USB2XXX 设备的驱动程序
- **依赖库**：
  - `ctypes`（Python 内置）
  - `usb_device`（位于 `..\examples\Python\USB2LIN` 目录）
  - `ldf_parser`（位于 `..\examples\Python\USB2LIN` 目录）
  - `usb2lin_ex`（位于 `..\examples\Python\USB2LIN` 目录）
  - `power_contrl`（位于 `..\examples\Python\USB2LIN` 目录，仅部分脚本需要）

### LDF 文件
- 所有脚本依赖统一的 LIN 描述文件（LDF 文件）
- 文件名为 `20250627-jh1-B_SUV-LHZCU_LIN8_V3.1.ldf`
- 该文件定义了 LIN 报文的调度表、信号定义等关键参数
- **路径自动识别**：只需将 LDF 文件放在脚本同级目录下即可，脚本会自动通过 `os.path.dirname(os.path.abspath(__file__))` 定位，无需手动配置绝对路径

---

## 通用配置项

每个脚本顶部的配置参数可根据实际需求修改：

| 参数名 | 说明 | 适用脚本 |
|--------|------|----------|
| `SERIAL_PORT` | 程控电源串口（如 COM25） | 3, 4, 5, 6 |
| `BAUDRATE` | 串口波特率（默认 115200） | 3, 4, 5, 6 |
| `TIMEOUT` | 串口超时时间（默认 1 秒） | 3, 4, 5, 6 |
| `LDF_FILE_PATH` | LDF 文件路径（自动定位，无需手动修改） | 全部 |
| `LIN1` | LIN 通道号（默认 0） | 全部 |
| `TEST_DURATION_MINUTES` | 测试持续时间（分钟） | 1, 2, 3 |

---

## 各脚本详细说明

---

### 1. Active_Wait_Mode_Switch_Test.py

#### 脚本功能
**雷达激活-等待模式切换测试**：验证雷达在接收到 `KickSnsrDetnEnb_l` 信号后能否正确地在激活状态和未激活状态之间切换。

#### 前提条件
- USB2XXX 设备已连接并正常工作
- 雷达已上电（12V）且 LIN 总线连接正常
- LDF 文件路径正确且文件存在

#### 跑之前配置
```python
TEST_DURATION_MINUTES = 2          # 测试持续时间（分钟）
RADAR_WORK_DURATION = 10          # 雷达激活后工作时间（秒）
ACTIVATION_WAIT = 1                # 激活后等待时间（秒）
# LDF_FILE_PATH 已自动定位脚本目录下的同名 LDF 文件，无需手动修改
```

#### 测试逻辑
```
1. 初始化 LIN 设备，解析 LDF 文件
2. 循环测试（达到设定时间前无限循环）：
   ├─ 发送 KickSnsrDetnEnb_l = 0（禁用雷达）
   ├─ 执行 LIN 调度表 1 秒
   ├─ 检查雷达状态是否为 Not_Active（期望：异常）
   ├─ 立即发送 KickSnsrDetnEnb_l = 1（启用雷达）
   ├─ 循环执行 LIN 调度表 1 秒让雷达完成激活
   ├─ 检查雷达状态是否正常
   └─ 雷达工作 10 秒，期间每秒监控状态
3. 到达设定时间后自动停止并输出测试结果
```

#### 监控的雷达状态信号
- `KickSnsrSts_l`（主状态）：期望 `Actived` 为正常
- `KickSnsrDfct_l`（故障状态）：期望 `Normal` 为正常
- `KickSnsrEleDfct_l`（电气故障）
- `KickSnsrLINRespErr_l`（LIN 响应错误）
- `KickSnsrOvrvltg_l`（过压状态）
- `KickSnsrPlayProtn_l`（播放保护状态）
- `KickSnsrUndrvltg_l`（欠压状态）

#### 异常判定
- 任何一次循环中雷达状态异常（`Fault` 或 `Not_Active`）则测试失败
- 手动 Ctrl+C 终止时安全关闭设备

---

### 2. Active_Wait_Mode_Switch_Test2.py

#### 脚本功能
**雷达激活-等待模式切换测试2**：与脚本1类似，但测试流程相反，验证雷达在激活和去激活过程中的状态变化。

#### 前提条件
- USB2XXX 设备已连接并正常工作
- 雷达已上电（12V）且 LIN 总线连接正常
- LDF 文件路径正确且文件存在

#### 跑之前配置
```python
TEST_DURATION_MINUTES = 2          # 测试持续时间（分钟）
RADAR_ACTIVE_DURATION = 10         # 激活状态持续时间（秒）
RADAR_INACTIVE_WAIT = 5            # 非激活状态等待时间（秒）
ACTIVATION_WAIT = 1                # 激活后等待时间（秒）
# LDF_FILE_PATH 已自动定位脚本目录下的同名 LDF 文件，无需手动修改
```

#### 测试逻辑
```
1. 初始化 LIN 设备，解析 LDF 文件
2. 循环测试（达到设定时间前无限循环）：
   ├─ 发送 KickSnsrDetnEnb_l = 1（启用雷达）
   ├─ 循环执行 LIN 调度表 1 秒让雷达完成激活
   ├─ 检查雷达状态是否正常
   ├─ 雷达保持激活状态 10 秒
   ├─ 发送 KickSnsrDetnEnb_l = 0（禁用雷达）
   ├─ 执行 LIN 调度表 1 秒
   └─ 检查雷达状态是否为 Not_Active（期望：异常）
3. 到达设定时间后自动停止并输出测试结果
```

#### 异常判定
- 启用雷达后状态不是 `Actived` 则测试失败
- 禁用雷达后状态不是 `Not_Active` 则测试失败

---

### 3. External_Power_On_Off_Startup_Test.py

#### 脚本功能
**雷达外部电源上下电启动测试**：验证雷达在外部电源反复上下电后能否正常工作，同时监控电源电流变化。

#### 前提条件
- USB2XXX 设备已连接并正常工作
- ITECH IT6121B 程控电源已通过串口连接
- 程控电源与雷达之间的电源线连接正确
- LDF 文件路径正确且文件存在

#### 跑之前配置
```python
SERIAL_PORT = "COM25"              # 程控电源串口（需根据实际修改）
BAUDRATE = 115200                 # 串口波特率
TEST_DURATION_MINUTES = 30        # 测试持续时间（分钟）
VOLTAGE = 12.0                     # 供电电压（V）
CURRENT_LIMIT = 4.0               # 限流值（A）
POWER_ON_WAIT = 10                 # 上电后 LIN 调度表运行时间（秒）
POWER_OFF_WAIT = 3                # 断电后等待时间（秒）
RADAR_CHECK_AFTER_POWER_ON = 2    # 上电后检查雷达的等待时间（秒）
# LDF_FILE_PATH 已自动定位脚本目录下的同名 LDF 文件，无需手动修改
```

#### 测试逻辑
```
1. 初始化 LIN 设备，解析 LDF 文件
2. 连接程控电源，设置限流 4A，开启输出 12V
3. 循环测试（达到设定时间前无限循环）：
   ├─ 发送 KickSnsrDetnEnb_l = 1（启用雷达）
   ├─ LIN 调度表运行 10 秒
   ├─ 控制程控电源断电
   ├─ 验证电流为 0（调试信息）
   ├─ 等待 3 秒后重新上电
   ├─ 上电后运行 LIN 调度表 2 秒
   └─ 检查雷达上电后工作是否正常
4. 测试结束后恢复 12V 供电并关闭串口
```

#### 日志文件
- 所有日志统一写入：`External_Power_On_Off_Startup_Test_lin_radar_monitor_{timestamp}.log`（含 LIN 雷达日志 + 电源操作日志）

#### 安全机制
- 程序异常或手动终止时会自动恢复 12V 供电
- 关闭串口时不会断电（保留雷达供电）

---

### 4. Long_Duration_Voltage_Fluctuation_Test.py

#### 脚本功能
**雷达长时间电压波动测试**：在 15 小时内按照设定的电压序列（13.5V → 9.0V → 13.5V → 16.0V → 12.0V）对雷达进行长时间供电测试，每个电压值持续 3 小时。

#### 前提条件
- USB2XXX 设备已连接并正常工作
- ITECH IT6121B 程控电源已通过串口连接
- 程控电源与雷达之间的电源线连接正确
- LDF 文件路径正确且文件存在
- **注意**：此测试持续时间较长（约 15 小时），确保测试期间电源稳定且不会中断

#### 跑之前配置
```python
SERIAL_PORT = "COM25"              # 程控电源串口（需根据实际修改）
BAUDRATE = 115200                 # 串口波特率
CURRENT_LIMIT = 4.0               # 限流值（A）

# 电压测试序列（电压值，单位V；持续时间，单位秒）
VOLTAGE_SEQUENCE = [
    (13.5, 3 * 3600),  # 步骤1: 13.5V 持续3小时
    (9.0, 3 * 3600),   # 步骤2: 9.0V 持续3小时
    (13.5, 3 * 3600),  # 步骤3: 13.5V 持续3小时
    (16.0, 3 * 3600),  # 步骤4: 16.0V 持续3小时
    (12.0, 3 * 3600)   # 步骤5: 12.0V 持续3小时
]
# LDF_FILE_PATH 已自动定位脚本目录下的同名 LDF 文件，无需手动修改
```

#### 测试逻辑
```
1. 初始化 LIN 设备，解析 LDF 文件
2. 连接程控电源，设置限流 4A，开启输出
3. 发送 KickSnsrDetnEnb_l = 1 使能雷达
4. LIN 调度表预热 3 秒
5. 按电压序列执行测试：
   ├─ 步骤1: 13.5V 持续 3 小时
   ├─ 步骤2: 9.0V 持续 3 小时
   ├─ 步骤3: 13.5V 持续 3 小时
   ├─ 步骤4: 16.0V 持续 3 小时
   └─ 步骤5: 12.0V 持续 3 小时
6. 每个步骤内每秒检查雷达状态
7. 每 30 秒记录当前电压和雷达状态
8. 测试完成后恢复 12V 供电并关闭串口
```

#### 日志输出示例
```
[TIME] 总测试时长: 15.0 小时
[STEP] 电压 1/5: 13.5V
[COUNTDOWN] 步骤 1 剩余 02:59:50，电压 13.503V | 雷达正常
```

#### 注意事项
- 测试过程中可随时按 Ctrl+C 手动终止
- 手动终止时会安全关闭电源并恢复 12V 供电
- 建议在测试开始前检查所有连接是否牢固

---

### 5. No_Target_Enable_Power_On_Off_Test.py

#### 脚本功能
**雷达无目标使能上下电测试**：模拟雷达在无目标检测场景下反复上下电的情况，分为快速上下电和慢速上下电两个阶段，验证雷达能否稳定工作。

#### 前提条件
- USB2XXX 设备已连接并正常工作
- ITECH IT6121B 程控电源已通过串口连接
- 程控电源与雷达之间的电源线连接正确
- LDF 文件路径正确且文件存在

#### 跑之前配置
```python
SERIAL_PORT = "COM25"              # 程控电源串口（需根据实际修改）
BAUDRATE = 115200                 # 串口波特率
VOLTAGE = 12.0                     # 供电电压（V）
CURRENT_LIMIT = 4.0               # 限流值（A）
RADAR_WORK_AFTER_POWER_ON = 2     # 上电后雷达工作时间（秒）
FAST_POWER_CYCLES = 100            # 快速上下电次数
SLOW_POWER_CYCLES = 100            # 慢速上下电次数
SLOW_POWER_OFF_WAIT = 3           # 慢速模式下断电等待时间（秒）
# LDF_FILE_PATH 已自动定位脚本目录下的同名 LDF 文件，无需手动修改
```

#### 测试逻辑
```
1. 初始化 LIN 设备，解析 LDF 文件
2. 连接程控电源，设置限流 4A，开启输出 12V
3. 发送 KickSnsrDetnEnb_l = 1 使能雷达
4. 阶段一：快速上下电 100 次
   ├─ 断电
   ├─ 立即上电
   ├─ 运行 LIN 调度表 2 秒
   └─ 检查雷达状态是否正常
5. 阶段二：3 秒间隔上下电 100 次
   ├─ 断电
   ├─ 运行 LIN 调度表 1 秒
   ├─ 检查雷达状态是否为 Not_Active（期望：异常）
   ├─ 等待 3 秒
   ├─ 上电
   ├─ 运行 LIN 调度表 2 秒
   └─ 检查雷达状态是否正常
6. 测试结束后恢复 12V 供电并关闭串口
```

#### 异常判定
- 阶段一中任何一次上电后雷达状态异常则测试失败
- 阶段二中任何一次上电后雷达状态异常则测试失败
- 断电后雷达状态应为 `Not_Active`（如检测到 `Actived` 会记录但不会失败）

---

### 6. Long_Term_Monitor_Foot_Kick_Signal.py

#### 脚本功能
**长期监控误脚踢信号测试（含周期上下电）**：长时间监控雷达脚踢检测信号，理论上无目标时不应出现脚踢信号。每5分钟为一轮，包含监控阶段和上下电操作，验证雷达在长期运行中的稳定性。

#### 前提条件
- USB2XXX 设备已连接并正常工作
- ITECH IT6121B 程控电源已通过串口连接
- 程控电源与雷达之间的电源线连接正确
- LDF 文件在脚本同级目录下即可自动识别
- **注意**：默认总测试时长为 60 小时（3600 分钟），可根据需求修改

#### 跑之前配置
```python
SERIAL_PORT = "COM25"              # 程控电源串口（需根据实际修改）
BAUDRATE = 115200                 # 串口波特率
VOLTAGE = 12.0                     # 供电电压（V）
CURRENT_LIMIT = 4.0               # 限流值（A）
MONITOR_DURATION = 300            # 每轮监控时长（秒，默认5分钟）
TOTAL_TEST_DURATION_MINUTES = 60 * 60  # 总测试时长（分钟，默认60小时）
MONITOR_INTERVAL = 0.02           # 监控轮询间隔（秒）
POWER_OFF_DURATION = 3            # 断电持续时间（秒）
POWER_ON_SETTLE = 5               # 上电后稳定等待时间（秒）
# LDF_FILE_PATH 已自动定位脚本目录下的同名 LDF 文件，无需手动修改
```

#### 测试逻辑
```
1. 初始化 LIN 设备，解析 LDF 文件
2. 连接程控电源，设置限流 4A，开启输出 12V
3. 发送 KickSnsrDetnEnb_l = 1 使能雷达（只发送一次）
4. 循环测试（每5分钟为一轮）：
   ├─ 监控阶段（5分钟）：
   │   ├─ 每 20ms 读取一次脚踢检测状态
   │   ├─ 理论上不应出现脚踢信号，若出现则记录误脚踢事件（时间、循环号）
   │   ├─ 每约 12 秒输出一次周期报告
   │   └─ 若雷达故障则终止测试
   ├─ 上下电阶段：
   │   ├─ 断电 3 秒
   │   ├─ 上电恢复 12V
   │   ├─ 等待 5 秒让雷达稳定
   │   └─ 重新发送 KickSnsrDetnEnb_l = 1 使能雷达
   └─ 若上下电后使能失败则终止测试
5. 达到总测试时长后输出汇总报告（含误脚踢次数、按阶段/循环统计）
```

#### 异常判定
- 监控阶段检测到雷达 `KickSnsrDfct_l = Fault` 则终止测试
- 上下电后无法重新使能雷达则终止测试
- 所有误脚踢事件均记录但不终止测试（只在最终报告中体现）

#### 日志文件
- 所有日志统一写入：`Long_Term_Monitor_Foot_Kick_Signal_lin_radar_monitor_{timestamp}.log`
- 测试结束额外生成：`Long_Term_Monitor_Foot_Kick_Signal_summary_{timestamp}.log`（汇总报告）

---

## 雷达状态信号说明

所有脚本均通过 LIN 总线读取雷达的状态信号，用于判断雷达是否正常工作：

| 信号名 | 说明 | 正常值 | 异常值 |
|--------|------|--------|--------|
| `KickSnsrSts_l` | 主状态 | `Actived` | `Not_Active` |
| `KickSnsrDfct_l` | 故障状态 | `Normal` | `Fault` |
| `KickSnsrEleDfct_l` | 电气故障 | `Normal` | `Fault` |
| `KickSnsrLINRespErr_l` | LIN 响应错误 | `Normal` | `Fault` |
| `KickSnsrOvrvltg_l` | 过压状态 | `Normal` | `Fault` |
| `KickSnsrPlayProtn_l` | 播放保护状态 | `Off` 或 `On` | 无 |
| `KickSnsrUndrvltg_l` | 欠压状态 | `Normal` | `Fault` |
| `KickSnsrKickDetnSts_l` | 脚踢检测状态 | `No_Kick` | `Kick` |

---

## 日志文件说明

脚本运行后会在脚本所在目录生成日志文件：

| 脚本 | 日志文件命名 |
|------|-------------|
| Active_Wait_Mode_Switch_Test.py | `{script_name}_lin_radar_monitor_{timestamp}.log` |
| Active_Wait_Mode_Switch_Test2.py | `{script_name}_lin_radar_monitor_{timestamp}.log` |
| External_Power_On_Off_Startup_Test.py | `{script_name}_lin_radar_monitor_{timestamp}.log`（含 LIN 日志 + 电源日志） |
| Long_Duration_Voltage_Fluctuation_Test.py | `{script_name}_lin_radar_monitor_{timestamp}.log`（含 LIN 日志 + 电源日志） |
| No_Target_Enable_Power_On_Off_Test.py | `{script_name}_lin_radar_monitor_{timestamp}.log`（含 LIN 日志 + 电源日志） |
| Long_Term_Monitor_Foot_Kick_Signal.py | `{script_name}_lin_radar_monitor_{timestamp}.log`（含 LIN 日志 + 电源日志）<br>`{script_name}_summary_{timestamp}.log`（汇总报告） |

> **说明**：所有电源操作日志（程控电源上下电、电压设置等）已合并到统一的 `lin_radar_monitor` 日志中，不再额外生成独立电源日志文件。

---

## 运行脚本

在命令行中进入脚本所在目录，然后运行：

```bash
cd F:\Scripts\usb2can_lin_pwm_example\usb2can_lin_pwm_example\radar_test_scripts
python Active_Wait_Mode_Switch_Test.py
```

---

## 故障排查

### USB2XXX 设备未检测到
- 检查 USB 线连接是否正常
- 确认 USB2XXX 驱动已正确安装
- 尝试重新插拔 USB 线

### 程控电源连接失败
- 检查串口线连接是否正常
- 确认串口号是否正确（可通过设备管理器查看）
- 检查串口是否被其他程序占用

### LDF 文件解析失败
- 确认 LDF 文件已放在脚本同级目录下
- 确认 LDF 文件格式是否完整且未被损坏
- 确认 LDF 文件与雷达固件版本匹配

### 雷达状态异常
- 检查雷达供电电压是否在 12V ± 10% 范围内
- 检查 LIN 总线连接是否良好
- 检查雷达是否存在物理损坏
