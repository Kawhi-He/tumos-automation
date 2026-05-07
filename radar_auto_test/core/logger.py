import sys
import os
import logging
import datetime

LOG_LEVEL_MAP = {
    "DEBUG": logging.DEBUG,
    "INFO": logging.INFO,
    "WARNING": logging.WARNING,
    "ERROR": logging.ERROR,
    "CRITICAL": logging.CRITICAL,
}

LEVEL_RANK = {"DEBUG": 0, "INFO": 1, "WARNING": 2, "ERROR": 3, "CRITICAL": 4}


class LineNumberFormatter(logging.Formatter):
    def format(self, record):
        frame = logging.currentframe()
        found_frame = None
        while frame is not None:
            if frame.f_code.co_filename != __file__:
                found_frame = frame
                break
            frame = frame.f_back
        if found_frame is not None:
            record.lineno = found_frame.f_lineno
        else:
            record.lineno = record.lineno
        return super().format(record)


LOG_FMT = "[%(asctime)s][%(levelname)-7s][%(filename)s:%(lineno)-4d] %(message)s"
DATE_FMT = "%Y-%m-%d %H:%M:%S"


def _make_handler(log_path, level):
    handler = logging.FileHandler(log_path, encoding="utf-8")
    handler.setLevel(level)
    handler.setFormatter(LineNumberFormatter(LOG_FMT, DATE_FMT))
    return handler


class LogManager:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def init(self, log_dir, timestamp):
        if self._initialized:
            return
        os.makedirs(log_dir, exist_ok=True)
        self.timestamp = timestamp

        self.all_log_path = os.path.join(log_dir, f"all_log_{timestamp}.log")
        self.port_log_path = os.path.join(log_dir, f"port_log_{timestamp}.log")
        self.error_log_path = os.path.join(log_dir, f"error_log_{timestamp}.log")

        self.all_logger = logging.getLogger("all")
        self.all_logger.setLevel(logging.DEBUG)
        self.all_logger.propagate = False
        self.all_logger.addHandler(_make_handler(self.all_log_path, logging.DEBUG))

        self.port_logger = logging.getLogger("port")
        self.port_logger.setLevel(logging.DEBUG)
        self.port_logger.propagate = False
        self.port_logger.addHandler(_make_handler(self.port_log_path, logging.DEBUG))

        self.error_logger = logging.getLogger("error")
        self.error_logger.setLevel(logging.WARNING)
        self.error_logger.propagate = False
        self.error_logger.addHandler(_make_handler(self.error_log_path, logging.WARNING))

        self._initialized = True

    def _log(self, logger, level, msg):
        logger.log(level, msg)

    def all(self, level, msg):
        self._log(self.all_logger, LOG_LEVEL_MAP.get(level, logging.INFO), msg)

    def port(self, level, msg):
        self._log(self.port_logger, LOG_LEVEL_MAP.get(level, logging.INFO), msg)

    def error(self, level, msg):
        self._log(self.error_logger, LOG_LEVEL_MAP.get(level, logging.WARNING), msg)

    def debug(self, msg):
        self.all("DEBUG", msg)

    def info(self, msg):
        self.all("INFO", msg)

    def warning(self, msg):
        self.all("WARNING", msg)
        self.error("WARNING", msg)

    def err(self, msg):
        self.all("ERROR", msg)
        self.error("ERROR", msg)
        self.port("ERROR", msg)

    def critical(self, msg):
        self.all("CRITICAL", msg)
        self.error("CRITICAL", msg)
        self.port("CRITICAL", msg)

    def port_send(self, data):
        if isinstance(data, bytes):
            hex_str = " ".join(f"{b:02X}" for b in data)
        else:
            hex_str = str(data)
        self.port("INFO", f"[SEND] {hex_str}")

    def port_recv(self, data):
        if isinstance(data, bytes):
            hex_str = " ".join(f"{b:02X}" for b in data)
        else:
            hex_str = str(data)
        self.port("INFO", f"[RECV] {hex_str}")

    def get_paths(self):
        return {
            "all": self.all_log_path,
            "port": self.port_log_path,
            "error": self.error_log_path,
        }


log_manager = LogManager()
