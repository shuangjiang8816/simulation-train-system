from train import StatusPool

import logging

logger = logging.getLogger(__name__)


def __get_data(status_pool: StatusPool) -> list:
    """传入实例，获取数据"""
    data: list = []
    for i in status_pool.train_list:
        status = i.package(
            [
                "number",
                "type",
                "station",
                "status",
                "interval",
                "line",
                "distance",
                "stop",
            ]
        )
        data.append(status)
    return data


def __render_log(log_list: list):
    """渲染日志"""
    for log in log_list:
        if log["message"] != "":
            if log["type"] == "info":
                logger.info(log["message"])
            elif log["type"] == "debug":
                logger.debug(log["message"])
            elif log["type"] == "error":
                logger.error(log["message"])
            elif log["type"] == "warning":
                logger.error(log["message"])
            else:
                logger.warning(f"未知的日志级别:{log['type']},{log['message']}")


# 采用HTTP协议对外发送数据
def http_post(status_pool: StatusPool, http_config: dict):
    """采用HTTP协议对外发送数据,返回日志信息"""
    import requests

    log: list = []
    data = __get_data(status_pool)

    try:
        result = requests.post(
            url=http_config["url"], json={"train": data}, timeout=http_config["timeout"]
        )
        if result.status_code == 200:
            log.append({"type": "info", "message": "列车状态已同步"})
        else:
            log.append({"type": "warning", "message": f"状态同步异常:{result.text}"})
    except Exception as e:
        log.append({"type": "error", "message": f"严重错误,请检查内网服务!:{e}"})
    finally:
        __render_log(log)


def udp_post(status_pool: StatusPool, udp_config: dict):
    """采用UDP协议对外发送数据"""
    import socket

    client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)  # 创建UDP实例
    server_address = (udp_config["ip"], udp_config["port"])  # 设置服务器目标IP
