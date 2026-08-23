import os
import json
import train

with open(os.path.join("info","command.json"),'r') as f:
    command_help = json.load(f)

def look(status_pool:train.StatusPool,command_list:list) -> None:
    """look命令解析函数"""
    if len(command_list) == 1:
        print("你可以使用look help来获取更多帮助信息")
    else:
        if command_list[1] == "free_line":
            print(f"当前空闲线路列表:{status_pool.free_line}")
        elif command_list[1] == "train":
            print(f"当前正在运行的列车:{status_pool.used_number}")
        elif command_list[1] == "help":
            print("="*30)
            print(command_help["look"])
            print("="*30)