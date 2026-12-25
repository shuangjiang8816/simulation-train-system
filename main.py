# 导入专属模块
import train
import command
import manager
import example_net as net

import os
import sys
import json
import time
import signal
import random
import logging
import threading
from typing import Any

global_manager = manager.GlobalManager()  # 创建全局管理器
global_manager.load_config("config.json")

logger = logging.getLogger(__name__)  # 日志初始化

# 信号注册
signal.signal(signal.SIGINT, global_manager.exit_system)
signal.signal(signal.SIGTERM, global_manager.exit_system)

logger.debug("开始初始化...")

with open(os.path.join("info", "journey.json")) as f:
    journey: dict[str, Any] = json.load(f)
with open(os.path.join("info", "info.json"), "r") as f:
    info: dict[str, Any] = json.load(f)
with open(os.path.join("info", "train.json"), "r") as f:
    train_info: dict[str, Any] = json.load(f)

# 创建一个状态机
status_pool = train.StatusPool(info, journey, train_info)
status_pool.max_number = global_manager.settings_config.max_train_number

logger.info("初始化完成")


def render(log_list):
    """日志渲染函数"""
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


def command_thread():
    """命令线程"""

    def __command_thread(log_list):
        """没什么作用，单纯为了方便错误处理，让代码更直观"""
        input_command = input().strip()
        if input_command != "":  # 空值检测
            command_list = input_command.split()  # 去除空格并分割
            if command_list[0] == "look":
                log_list.append(command.look(status_pool, command_list))
            elif command_list[0] == "query":
                log_list.append(command.query(status_pool, command_list))
            elif command_list[0] == "tick":
                log_list.append(command.tick(status_pool, global_manager, command_list))
            elif command_list[0] == "reload":
                global_manager.load_config("config.json")
                log_list.append(
                    {
                        "type": "info",
                        "message": "重载成功!部分设置需等待下一刻或者当前实例销毁后生效!",
                    }
                )
            else:
                log_list.append({"type": "warning", "message": "未知命令!"})
        else:
            log_list.append({"type": "warning", "message": "命令为空!"})

    while True:
        log_list: list = []
        try:
            __command_thread(log_list)
        except Exception as e:
            log_list.append({"type": "error", "message": f"发生错误！{e}"})
        render(log_list)


command_threading = threading.Thread(target=command_thread, daemon=True)
command_threading.start()
logger.info(f"命令系统已启动")


def control_net():
    """在主线程中管理网络通信"""
    net_config = global_manager.net_config

    if net_config.mode == "":
        pass  # 是否启用网络通信
    elif net_config.mode == "http":
        net.http_post(status_pool, net_config.http_config)
    elif net_config.mode == "udp":
        net.udp_post(status_pool, net_config.udp_config)


def main():
    start = time.time()
    info: list = []  # 循环内创建确保每次循环清空列表
    status_pool.tick += 1

    # 每次循环尝试添加一辆列车
    if status_pool.can_use_number != []:
        train_number = random.choice(
            status_pool.can_use_number
        )  # 随机选择一辆列车，选取列车字典
        for train_info in status_pool.train_info_list:
            if train_info["number"] == train_number:
                number = status_pool.train_info_list.index(train_info)  # 获取索引
                break
        train_dict = status_pool.train_info_list[
            number
        ]  # number是索引，train_dict是字典

        line_dict = train.random_line(status_pool)
        if line_dict["code"] == 200:
            line = line_dict["message"]
            info.append(
                {"type": "debug", "message": f"已选取{line_dict['message']}线路"}
            )
        else:
            info.append({"type": "debug", "message": line_dict["message"]})

        result = status_pool.add_train(train_dict["type"], train_dict["number"], line)
        info.append({"type": "info", "message": result["message"]})

    message_list = status_pool.train_run(status_pool)  # 每tick计算列车运行情况

    # 添加运行后日志到日志列表中
    for i in message_list:
        info.append(i)

    net_thread = threading.Thread(target=control_net, daemon=True)
    net_thread.start()

    # 日志统一处理
    render(info)

    # 每次循环休眠
    run_time = time.time() - start  # 时间矫正
    if global_manager.settings_config.tick_time > run_time:
        time.sleep(global_manager.settings_config.tick_time - run_time)


try:
    while global_manager.run:
        main()
except SystemExit:
    logger.info("进程已结束，退出代码为0")
    sys.exit(0)
