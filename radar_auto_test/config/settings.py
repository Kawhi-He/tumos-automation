import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(BASE_DIR)
ROOT_DIR = os.path.dirname(PROJECT_DIR)

SDK_PYTHON_PATH = os.path.join(ROOT_DIR, "sdk", "api", "python")
USB2LIN_PATH = os.path.join(ROOT_DIR, "examples", "Python", "USB2LIN")

LDF_FILE_NAME = "20250627-jh1-B_SUV-LHZCU_LIN8_V3.1.ldf"
LDF_FILE_PATH = os.path.join(PROJECT_DIR, LDF_FILE_NAME).encode('ascii')

LIN_CHANNEL = 0

UDS_REQ_ID = 0x3C
UDS_RES_ID = 0x3D
UDS_NAD = 0x6F
UDS_TIMEOUT_MS = 200

POWER_PORT = "COM25"
POWER_BAUDRATE = 115200
POWER_TIMEOUT = 1

POWER_VOLTAGE = 12.0
POWER_CURRENT_LIMIT = 4.0

LOG_DIR = os.path.join(PROJECT_DIR, "logs")

NEW_SN_1 = "RADAR2025SN0000001"
NEW_SN_2 = "RADAR2025SN0000002"
