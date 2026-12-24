from dataclasses import dataclass

import json
import signal
import logging

logger = logging.getLogger(__name__)

@dataclass
class SettingsConfig:
    """全局设置"""
    max_train_number: int
    tick_time: float

@dataclass
class NetConfig:
    mode: str
    http_config: dict
    udp_config: dict


class GlobalManager:
    """管理程序启停和重载等全局性配置"""
    def __init__(self):
        self.run = True # 主线程运行态

        self.settings_config: SettingsConfig
        self.net_config: NetConfig

        # 信号注册
        signal.signal(signal.SIGINT, self.exit_system)
        signal.signal(signal.SIGTERM, self.exit_system)

    def load_config(self, config_path):
        """载入配置文件，分配给相应的字段/数据类"""
        # 读取全局配置
        with open(config_path,'r') as f:
            config: dict = json.load(f)
        # 配置
        self.settings_config = SettingsConfig(**config['settings'])
        self.net_config = NetConfig(**config['net'])
        # 日志初始化
        log_config = config['log'] # 提取日志配置
        if log_config["level"] == "info": level = logging.INFO
        elif log_config["level"] == "debug": level = logging.DEBUG
        logging.basicConfig(
            level = level,
            format = log_config["format"],
            datefmt = log_config["datefmt"],
        )

    def exit_system(self,sig,frame):
        self.run = False # 关闭主线程
        logger.info(f"程序正在关闭...")
        raise SystemExit(0)