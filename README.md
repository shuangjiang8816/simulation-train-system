# 一个完全基于python标准库的模拟列车运行系统<br>
## 优点：<br>
1. 绝大部分数据由json文件提供，无需过多修改代码即可实现不同的模拟<br>
2. 配置文件支持重载，运行速率支持tick命令调节<br>
3. 自带网络支持：example_net中实现了使用HTTP和UDP两种协议对外发送模拟运行数据
---
## 部署方法：
下载源代码<br>
```bash
git clone https://github.com/shuangjiang8816/simulation-train-system.git
cd simulation-train-system
python3 main.py
```
确保系统中存在python解释器<br>  

--- 
## 配置文件解读：
```json
{   
    "log":{
        "level": "info",                                   // 日志等级log level
        "format": "%(asctime)s [%(name)s/%(levelname)s]: %(message)s",// 日志格式
        "datefmt":"[%Y-%m-%d %H:%M:%S]"                    // 日期格式
    },
    "settings":{
        "max_train_number":6,                              // 最大列车数量
        "tick_time":1,                                     // 运行速率 s/t
        "net_mode":"http"                                  // 网络通信模式：空，http,udp
    },
    "net":{
        "http_config":{
            "url":"http://127.0.0.1:8080/api/v1/train/position",// http协议下目标url
            "timeout":5                                         // http协议下超时时间
        },
        "udp_config":{
            "ip":"127.0.0.1",                                   // UDP协议下目标ip
            "port":11451,                                       // UDP协议下目标端口
            "timeout":5                                         // UDP协议下超时时间
        }
    }
}
```

## **注：如果启用了HTTP协议进行数据发送，需要依赖requests库:**
linux:
```bash
source venv/bin/activate # if you have python venv 
python -m pip install requests
```
windows:
```bash
venv\Scripts\activate # if you have python venv 
python -m pip install requests
```