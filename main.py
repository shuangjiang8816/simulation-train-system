# 导入专属模块
import train
import command
import settings

import os
import json
import time
import signal
import random
import requests
import threading


setting = settings.Settings()
setting.load_config("config.json") # setting类需要调用load_config()初始化

signal.signal(signal.SIGINT,setting.quit)
signal.signal(signal.SIGTERM,setting.quit)

setting.log_system.debug("开始初始化...")

with open(os.path.join("info","journey.json")) as f: journey:dict = json.load(f)
with open(os.path.join("info","info.json"),'r') as f: info = json.load(f)
with open(os.path.join("info","train.json"),'r') as f: train_info = json.load(f)

# 创建一个状态机
status_pool = train.StatusPool(info,journey,train_info)
status_pool.max_number = setting.config["settings"]["max_train_number"]

setting.log_system.info("初始化完成")

def render(log_list):
    """日志渲染函数"""
    for log in log_list:
        if log["message"] != "":
            if log["type"] == "info":   
                setting.log_system.info(log["message"])
            elif log["type"] == "debug":
                setting.log_system.debug(log["message"])
            elif log["type"] == "error":
                setting.log_system.error(log["message"])
            elif log["type"] == "warning":
                setting.log_system.error(log["message"])
            else:
                setting.log_system.warning(f"未知的日志级别:{log["type"]},{log["message"]}")

def command_thread():
    """命令线程"""
    def __command_thread(log_list):
        """没什么作用，单纯为了方便错误处理，让代码更直观"""
        input_command = input().strip()
        if input_command != "": # 空值检测
            command_list = input_command.split() # 去除空格并分割
            if command_list[0] == "look":
                log_list.append(command.look(status_pool,command_list))
            elif command_list[0] == "query":
                log_list.append(command.query(status_pool,command_list))
            elif command_list[0] == "tick":
                log_list.append(command.tick(status_pool,setting,command_list))
            elif command_list[0] == "reload":
                setting.load_config("config.json")
                log_list.append({"type":"info","message":"重载成功!部分设置需等待下一刻或者当前实例销毁后生效!"})
            else:
                log_list.append({"type":"warning","message":"未知命令!"})
        else:
            log_list.append({"type":"warning","message":"命令为空!"})

    while True:
        log_list:list = []
        try:
            __command_thread(log_list)
        except Exception as e:
            log_list.append({"type":"error","message":f"发生错误！{e}"})
        render(log_list)

command_thread = threading.Thread(target=command_thread,daemon=True)
command_thread.start()
setting.log_system.info(f"命令系统已启动")

url = "http://127.0.0.1:8080/api/v1/train/position"
def post():
    data:list = []
    info:list = []

    for i in status_pool.train_list:
        status = i.package(["number", "type", "station","status","interval","line","distance","stop"])
        data.append(status)

    try:
        result = requests.post(url=url,json={"train":data},timeout=1)
        if result.status_code == 200:
            info.append({"type":"info","message":"列车状态已同步"})
        else:
            info.append({"type":"warning","message":"状态同步异常:{result.text}"})
    except Exception as e:
        info.append({"type":"error","message":f"严重错误,请检查内网服务!:{e}"})
    finally:
        render(info)

status_pool.tick = 0

def main(): 
    while setting.run:
        start = time.time()
        info:list = [] # 循环内创建确保每次循环清空列表
        status_pool.tick += 1

        # 每次循环尝试添加一辆列车
        if status_pool.can_use_number != []:
            train_number = random.choice(status_pool.can_use_number) # 随机选择一辆列车，选取列车字典
            for train_info in status_pool.train_info_list:
                if train_info["number"] == train_number:
                    number = status_pool.train_info_list.index(train_info) # 获取索引
                    break
            train_dict = status_pool.train_info_list[number] # number是索引，train_dict是字典

            line_dict = train.random_line(status_pool)
            if line_dict["code"] == 200:
                line = line_dict["message"]
                info.append({"type":"debug","message":f"已选取{line_dict['message']}线路"})
            else:
                info.append({"type":"debug","message":line_dict["message"]})

            result = status_pool.add_train(train_dict["type"], train_dict["number"], line)
            info.append({"type":"info","message":result["message"]})

        message_list = status_pool.train_run(status_pool) # 每tick计算列车运行情况

        for i in message_list:
            info.append(i)

        post_thread = threading.Thread(target=post,daemon=True)
        post_thread.start()

        # 日志统一处理
        render(info)

        # 每次循环休眠
        run_time = time.time()-start # 时间矫正
        if setting.tick_time > run_time:
            time.sleep(setting.tick_time - run_time)

main()
setting.log_system.info("进程已结束")
