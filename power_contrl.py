import serial
import time
import datetime
import sys

class ITECH_IT6121B:
    def __init__(self, port, baudrate, timeout=1):
        self.ser = None
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self.is_connected = False
        self.is_output_on = False
        self.log_file = "power_supply_test.log"

    def set_log_file(self, log_file):
        self.log_file = log_file

    def connect(self):
        try:
            self.ser = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                bytesize=serial.EIGHTBITS,
                stopbits=serial.STOPBITS_ONE,
                parity=serial.PARITY_NONE,
                timeout=self.timeout,
                xonxoff=False,
                rtscts=False,
                dsrdtr=False
            )
            if self.ser.is_open:
                self.is_connected = True
                self.log(f"[OK] 串口 {self.port} 连接成功，波特率 {self.baudrate}")
                self.send_cmd("SYST:REM")
                idn = self.query("*IDN?")
                self.log(f"[OK] 设备识别成功: {idn}")
                return True
            else:
                self.log(f"[ERROR] 串口 {self.port} 打开失败")
                return False
        except Exception as e:
            self.log(f"[ERROR] 连接失败: {str(e)}")
            return False

    def send_cmd(self, cmd):
        if not self.is_connected:
            self.log("[ERROR] 未连接电源，无法发送指令")
            return False
        try:
            cmd = cmd + "\r\n"
            self.ser.write(cmd.encode('utf-8'))
            time.sleep(0.05)
            return True
        except Exception as e:
            self.log(f"[ERROR] 发送指令失败: {str(e)}")
            return False

    def query(self, cmd):
        if not self.is_connected:
            return None
        self.send_cmd(cmd)
        try:
            data = self.ser.readline().decode('utf-8').strip()
            return data
        except Exception as e:
            self.log(f"[ERROR] 读取响应失败: {str(e)}")
            return None

    def set_voltage(self, voltage):
        if not 0 <= voltage <= 20.0:
            self.log(f"[ERROR] 电压 {voltage}V 超出范围（0-20V）")
            return False
        return self.send_cmd(f"VOLT {voltage:.3f}")

    def set_current(self, current):
        if not 0 <= current <= 5.0:
            self.log(f"[ERROR] 电流 {current}A 超出范围（0-5A）")
            return False
        return self.send_cmd(f"CURR {current:.3f}")

    def output_on(self):
        if self.send_cmd("OUT 1"):
            self.is_output_on = True
            self.log("[POWER] 电源输出已开启")
            return True
        return False

    def output_off(self):
        self.send_cmd("VOLT 0")
        if self.send_cmd("OUT 0"):
            self.is_output_on = False
            self.log("[POWER] 电源输出已关闭")
            return True
        return False

    def read_actual_voltage(self):
        res = self.query("MEAS:VOLT?")
        try:
            return float(res) if res else None
        except:
            return None
            
    def read_actual_current(self):
        res = self.query("MEAS:CURR?")
        try:
            return float(res) if res else None
        except:
            return None

    def close(self):
        self.log("[SECURITY] 执行安全关闭...")
        if self.is_connected:
            self.output_off()
            self.ser.close()
            self.is_connected = False
            self.log("[OK] 串口已安全关闭")

    def log(self, msg):
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_msg = f"[{timestamp}] {msg}"
        print(log_msg)
        sys.stdout.flush()
        try:
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(log_msg + "\n")
                f.flush()
        except Exception as e:
            print(f"[ERROR] 写入日志文件失败: {str(e)}")
            sys.stdout.flush()