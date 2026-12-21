import json
import logging

from dataclasses import dataclass

@dataclass
class HttpConfig:
    url:str | None = None    # http协议地址
    timeout:int | None = None# http超时时间

@dataclass
class UdpConfig:
    ip:str | None = None      # udp协议目标ip
    port:int | None = None    # udp协议目标端口
    timeout:int | None = None # udp协议超时时间  

class Settings:
    def __init__(self):
        # 全局设置
        self.tick_time:int = 0 # 设置tick速度，单位秒，意为tick_time秒/tick
        self.log_system = None # 该字段留作log日志功能使用
        self.config:dict = {} # 配置文件
        self.log_level:str = ""
        self.run = True # 主循环控制
        # net通信设置
        self.net_mode:str = None    # 通信模式 
        self.http_config: HttpConfig
        self.udp_config: UdpConfig

    def load_config(self,config_path):
        """初始化，读取配置"""
        # 读取配置文件
        with open(config_path, 'r') as f: self.config = json.load(f)
        log_config = self.config["log"]
        setting_config = self.config["settings"]
        
        # 分配log配置
        if log_config["level"] == "info": level = logging.INFO
        elif log_config["level"] == "debug": level = logging.DEBUG
        logging.basicConfig(
            level = level,
            format = log_config["format"],
            datefmt = log_config["datefmt"],
        )
        self.tick_time = setting_config["tick_time"]
        self.log_system = logging.getLogger(__name__)

        # 分配net配置
        self.net_mode:str = setting_config['net_mode']
        # 配置展开
        self.http_config = HttpConfig(**self.config["http_settings"])
        self.udp_config = UdpConfig(**self.config["udp_settings"])

    def quit(self,sig,frame):
        self.run = False # 关闭主线程
        self.log_system.info(f"程序正在关闭,正在等待主线程结束(当前tick结束),如果你每tick间设置时长较长,可以按ctrl+z结束程序")
        raise SystemExit(0)