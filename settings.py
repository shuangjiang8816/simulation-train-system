import json
import logging

class Settings:
    def __init__(self):
        self.tick_time:int = 0 # 设置tick速度，单位秒，意为tick_time秒/tick
        self.log_system = None # 该字段留作log日志功能使用
        self.config:dict = {} # 配置文件

    def load_config(self):
        """初始化，读取配置"""
        # 读取配置文件
        with open("config.json", 'r') as f:
            config = json.load(f)
        log_config = config["log"]
        setting_config = config["settings"]
        # 分配log配置
        if log_config["level"] == "info": level = logging.INFO
        elif log_config["level"] == "debug": level = logging.DEBUG
        logging.basicConfig(
            level = level,
            format = log_config["format"],
            datefmt = log_config["datefmt"]
        )
        self.config = config
        self.tick_time = setting_config["tick_time"]
        self.log_system = logging.getLogger(__name__)