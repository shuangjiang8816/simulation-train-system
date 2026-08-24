import os
import json
import train

with open(os.path.join("info","command.json"),'r') as f:
    command_help = json.load(f)

def look(status_pool:train.StatusPool,command_list:list) -> dict:
    """look命令解析函数"""
    info:dict = {"type":"info","message":""}
    if len(command_list) == 1:
        info["message"] = "你可以使用look help来获取更多帮助信息"
    else:
        if command_list[1] == "free_line":
            info["message"] = f"当前空闲线路列表:{status_pool.free_line}"
        elif command_list[1] == "train":
            info["message"] = f"当前正在运行的列车:{status_pool.used_number}"
        elif command_list[1] == "help":
            info["message"] = f"\n{'='*30}\n{command_help['look']}\n{'='*30}"
    return info

def query(status_pool:train.StatusPool,command_list:list) -> dict:
    """query命令解析函数"""
    info:dict = {"type":"info","message":""}
    if len(command_list) == 1:
        info["message"] = "你可以使用query help来获取更多帮助信息"
    else:
        if command_list[1] == "train":
            if len(command_list) == 2:
                info["message"] = "语法错误,你可以使用query help来获取更多帮助信息"
            else:
                for i in status_pool.train_list:
                    if i.number == command_list [2]:
                        info["message"] =  f"{i.number}列车信息:\n\t列车规格:{i.type}\n\t列车所行驶的线路:{i.line}\n\t运行情况:{i.active}\n\t列车位置:{i.interval}区间,距离下一站{i.distance/1000}km\n\t是否为环线:{i.loop}"
                        break
        elif command_list[1] == "tick":
            info["message"] = f"当前经过的刻数:{status_pool.tick}"

        elif command_list[1] == "help":
            info["message"] = f"\n{'='*30}\n{command_help['query']}\n{'='*30}"

    return info