import json
import logging
import requests

# 读取配置文件
with open("config.json", 'r') as f:
    config = json.load(f)
    log_config = config["log"]
# 分配log配置
if log_config["level"] == "info": level = logging.INFO
elif log_config["level"] == "debug": level = logging.DEBUG
logging.basicConfig(
    level = level,
    format = log_config["format"],
    datefmt = log_config["datefmt"]
)
# 导入专属模块
import train
import command

import os
import time
import random
import threading

log = logging.getLogger(__name__)
log.debug("开始初始化...")

# 创建一个状态机
status_pool = train.StatusPool()
status_pool.max_number = config["settings"]["max_train_number"]

# 读取配置文件
with open(os.path.join("info","info.json"),'r') as f:
    info = json.load(f)
status_pool.line_status = info["line_dict"]
status_pool.can_use_number = info["train_number"]

log.info("初始化完成")

def command_thread():
    """命令线程"""
    result:dict = {"message":""}
    while True:
        input_command = input().strip()
        if input_command != "": # 空值检测
            command_list = input_command.split() # 去除空格并分割
            if command_list[0] == "look":
                retult = command.look(status_pool,command_list)
            elif command_list[0] == "query":
                result = command.query(status_pool,command_list)
            else:
                result["message"] = "未知命令!"
        else:
            result["message"] = "命令为空!"

        log.info(result["message"])

command_thread = threading.Thread(target=command_thread,daemon=True)
command_thread.start()
log.info(f"命令系统已启动")

url = "http://127.0.0.1:8080/api/v1/train/position"
def post():
    data = []
    for i in status_pool.train_list:
        status = i.package(["number", "type", "station","status","interval","line","distance","stop"])
        data.append(status)

    try:
        result = requests.post(url=url,json={"train":data},timeout=1)
        if result.status_code == 200:
            log.info("列车状态已同步")
        else:
            log.info(f"状态同步异常:{result.text}")
    except Exception as e:
        log.error(f"严重错误,请检查内网服务!:{e}")

status_pool.tick = 0

def main(): 
    while True:
        status_pool.tick += 1
        # 每次循环尝试添加一辆列车
        train_type_num = random.randint(0,2)
        if train_type_num == 0:
            train_type = "small"
        elif train_type_num == 1:
            train_type = "medium"
        else:
            train_type = "huge"

        number_dict = train.random_train_number(status_pool)
        if number_dict["code"] == 200:
            number = number_dict["message"]
            log.debug(number_dict["message"])
        else:
            log.debug(f"无法选取编号!")

        line_dict = train.random_line(status_pool)
        if line_dict["code"] == 200:
            line = line_dict["message"]
            log.debug(f"已选取{line_dict['message']}线路")
        else:
            log.debug(line_dict["message"])

        if number_dict["code"] == 200 and line_dict["code"] == 200:
            result = status_pool.add_train(train_type, number, line)
            log.info(result["message"])
        else:
            log.info("本tick内无新增列车")

        message_list = status_pool.train_run(status_pool) # 每tick计算列车运行情况

        post_thread = threading.Thread(target=post,daemon=True)
        post_thread.start()
        
        for i in message_list:
            log.info(i)

        # 每次循环休眠
        time.sleep(1)

main()
log.info("进程已结束")