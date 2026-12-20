# 无实际意义，用于代码注释
from settings import HttpConfig,UdpConfig
from train import StatusPool


def _get_data(status_pool:StatusPool) -> list:
    """传入实例，获取数据"""
    data:list = []
    for i in status_pool.train_list:
        status = i.package(["number", "type", "station","status","interval","line","distance","stop"])
        data.append(status)
    return data

# 采用HTTP协议对外发送数据
def http_post(status_pool:StatusPool,http_config: HttpConfig) -> list:
    """采用HTTP协议对外发送数据,返回日志信息"""
    import requests
    log:list = []
    data = _get_data(status_pool)

    try:
        result = requests.post(url=http_config.url,json={"train":data},timeout=http_config.timeout)
        if result.status_code == 200:
            log.append({"type":"info","message":"列车状态已同步"})
        else:
            log.append({"type":"warning","message":f"状态同步异常:{result.text}"})
    except Exception as e:
        log.append({"type":"error","message":f"严重错误,请检查内网服务!:{e}"})
    finally:
        return log

def udp_post(status_pool:StatusPool, udp_config: UdpConfig):
    """采用UDP协议对外发送数据"""    
    import socket
    client = socket.socket(socket.AF_INET,socket.SOCK_DGRAM) # 创建UDP实例
    server_address = (udp_config.ip,udp_config.port) # 设置服务器目标IP