import json
import logging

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
        self.http_url:str = None    # http协议地址
        self.http_timeout:int = None# http超时时间
        
        self.udp_ip:str = None      # udp协议目标ip
        self.udp_port:int = None    # udp协议目标端口
        self.udp_timeout:int = None # udp协议超时时间  

    def load_config(self,config_path):
        """初始化，读取配置"""
        # 读取配置文件
        with open(config_path, 'r') as f: config = json.load(f)
        log_config = config["log"]
        setting_config = config["settings"]
        
        # 分配log配置
        if log_config["level"] == "info": level = logging.INFO
        elif log_config["level"] == "debug": level = logging.DEBUG
        logging.basicConfig(
            level = level,
            format = log_config["format"],
            datefmt = log_config["datefmt"],
        )
        self.config = config
        self.tick_time = setting_config["tick_time"]
        self.log_system = logging.getLogger(__name__)

        # 分配net配置
        http_settings = config["http_settings"]
        self.net_mode:str = setting_config['net_mode'] 
        self.http_url:str = http_settings['url']
        self.http_timeout:int = http_settings['timeout']
        
        udp_settings = config["udp_settings"]
        self.udp_ip:str = udp_settings['ip']
        self.udp_port:int = udp_settings['port']
        self.udp_timeout:int = udp_settings['timeout']


    def quit(self,sig,frame):
        self.run = False # 关闭主线程
        self.log_system.info(f"程序正在关闭,正在等待主线程结束(当前tick结束),如果你每tick间设置时长较长,可以按ctrl+z结束程序")