import os
import json
import train
import logging

logger = logging.getLogger(__name__)  # 日志初始化

with open(os.path.join("info", "command.json"), "r") as f:
    command_help = json.load(f)

info: dict = {"type": "info", "message": ""}  # 提为全局变量，起模板作用


def look(status_pool: train.StatusPool, command_list: list) -> dict:
    """look命令解析函数"""
    if len(command_list) == 1:
        info["message"] = "你可以使用look help来获取更多帮助信息"
    else:
        if command_list[1] == "free_line":
            info["message"] = f"当前空闲线路列表:{status_pool.free_line}"
        elif command_list[1] == "train":
            info["message"] = f"当前正在运行的列车:{status_pool.used_number}"
        elif command_list[1] == "help":
            info["message"] = f"\n{'=' * 30}\n{command_help['look']}\n{'=' * 30}"
    return info


def query(status_pool: train.StatusPool, command_list: list) -> dict:
    """query命令解析函数"""
    if len(command_list) == 1:
        info["message"] = "你可以使用query help来获取更多帮助信息"
    else:
        if command_list[1] == "train":
            if len(command_list) == 2:
                info["message"] = "语法错误,你可以使用query help来获取更多帮助信息"
            else:
                for i in status_pool.train_list:
                    if i.number == command_list[2]:
                        result: dict = i.package(
                            [
                                "number",
                                "type",
                                "line",
                                "active",
                                "interval",
                                "distance",
                                "loop",
                            ]
                        )
                        info["message"] = (
                            f"{result['number']}列车信息:\n\t列车规格:{result['type']}\t列车所行驶的线路:{result['line']}\n\t运行情况:{result['active']}\t列车位置:{result['interval']}区间,距离下一站{result['distance'] / 1000}km\n\t是否为环线:{result['loop']}"
                        )
                        break

        elif command_list[1] == "help":
            info["message"] = f"\n{'=' * 30}\n{command_help['query']}\n{'=' * 30}"

    return info


def tick(status_pool: train.StatusPool, global_manager, command_list: list) -> dict:
    """tick命令解析函数"""
    command_list_long = len(command_list)
    if command_list_long == 1:
        info["message"] = "你可以使用tick help来获取帮助"
    else:
        if command_list[1] == "rate":
            if command_list_long == 3:  # 命令合法性校验
                tick_number = command_list[2]
                try:
                    tick_number = float(tick_number)
                    global_manager.settings_config.tick_time = tick_number
                    info["message"] = (
                        f"已将模拟器的速率修改为{global_manager.settings_config.tick_time}秒/刻，请等待下一刻生效"
                    )
                except Exception as e:
                    info["message"] = "错误,第三个参数不合法!"
            else:
                info["message"] = "错误，缺少第三个参数"
        elif command_list[1] == "query":
            info["message"] = f"当前经过的刻数:{status_pool.tick}"
        elif command_list[1] == "help":
            info["message"] = f"\n{'=' * 30}\n{command_help['tick']}\n{'=' * 30}"
    return info
