from core.error import ConfigUnreasonable

from dataclasses import dataclass

import random
import json
import os


class Train:
    def __init__(self, **kwargs):
        self.station_list: list = kwargs["station_list"]  # 记录站点列表
        self.station: str = kwargs["station"]  # 标识当前所在站点
        self.active: bool = kwargs["active"]  # 记录火车是否停运
        self.number: str = kwargs["number"]  # 火车编号
        self.status: str = kwargs[
            "status"
        ]  # 记载当前状态，station为再站点，prepare为准备出发，interval为区间行驶
        self.speed: int = kwargs["speed"]  # 记录火车运行速度
        self.seat: dict = kwargs["seat"]  # 记录座位占用情况
        self.loop: bool = kwargs["loop"]  # 检测是否是环线
        self.type: str = kwargs["type"]  # 火车类型
        self.line: str = kwargs["line"]  # 标识火车运行的线路
        self.stop: int = kwargs["stop"]  # 标识在该站点停顿时长
        self.interval: str = ""  # 标识当前所在的区间
        self.distance: int = 0  # 记录当前区间的剩余距离

    def package(self, need_list: list):
        """打包函数，根据需求列表返回类内容"""
        result: dict = {}
        for i in need_list:
            data = getattr(self, i)
            result[i] = data

        return result

    def query_interval(self, line_info, interval_info) -> str:  # 返回这个区间的名称
        """在站点时，用于查询列车将驶入的区间"""
        try:
            number = self.station_list.index(self.station)
            next_station = self.station_list[number + 1]  # 获取下一站
            for k, v in interval_info.items():
                if (
                    self.station in v["station"] and next_station in v["station"]
                ):  # 根据两端站点确定区间
                    return k
        except IndexError as e:
            # 如果没有ruturn,走到了这里，意味着配置文件不合理，返回抛出错误强制终止
            raise ConfigUnreasonable(
                f"\n系统无法找到{self.station}的下一站!可能是路线配置文件错误！\n列车:{self.number}\t站点:{self.station}"
            )
        raise ConfigUnreasonable(
            f"\n系统无法找到{self.station}的下一站!可能是路线配置文件错误！\n列车:{self.number}\t站点:{self.station}"
        )

    def query_station(self, line_info, interval_info) -> str:
        """在区间时，用于查询列车将驶入的站点"""
        # 循环区间列表，获取站点信息
        for k, v in interval_info.items():
            if k == self.interval:  # 取得区间站点数据
                interval_station = v["station"]
                break

        number = 0
        # 按顺序取第二个即可
        for i in self.station_list:
            if i in interval_station:
                number += 1
            if number == 2:
                return i
        raise ConfigUnreasonable(
            f"\n系统无法找到{self.station}的下一站!可能是路线配置文件错误！\n列车:{self.number}\t站点:{self.station}"
        )

    def __arrive_station(self, status_pool) -> dict:
        """到达站点，即驶出区间"""
        interval: str = self.query_interval(
            status_pool.line_info, status_pool.interval_info
        )  # 查询区间
        self.station = self.query_station(
            status_pool.line_info, status_pool.interval_info
        )  # 查询站点
        self.stop = random.randint(3, 5)
        self.status = "station"
        status_pool.interval_info[interval]["active"] = False  # 将区间标为flase
        return {
            "type": "info",
            "message": f"{self.number}列车到达{self.station}站,将会停留{self.stop}分钟",
            "action": "",
        }

    def __check_set_off(self, status_pool) -> dict:
        """prepare状态下是否可出发检测"""
        log_dict: dict = {"type": "info", "message": "", "action": ""}

        if (
            status_pool.interval_info[self.interval]["active"] == False
        ):  # 检测是否可出发
            status_pool.interval_info[self.interval]["active"] = False
            self.status = "interval"
            log_dict = {
                "type": "info",
                "message": f"延迟发车的{self.number}列车在{self.station}发车",
                "action": "",
            }
        return log_dict

    def __leave_station(self, status_pool) -> dict:
        """离开站点，即驶入区间"""
        log_dict: dict = {"type": "info", "message": "", "action": ""}
        # 查找下一个区间，如果为终点站且不为环线，则走else分支掉头
        if self.station != self.station_list[-1] or self.loop:
            interval: str = self.query_interval(
                status_pool.line_info, status_pool.interval_info
            )

            self.interval = interval  # 更新区间名称
            self.distance = status_pool.interval_info[interval][
                "distance"
            ]  # 获取区间距离

            if (
                status_pool.interval_info[interval]["active"] == True
            ):  # 检测区间是否占用
                self.status = "prepare"  # 占用时状态改为准备
                log_dict = {
                    "type": "info",
                    "message": f"{self.number}列车在{self.station}站,因{self.interval}区间被其他列车占用,延迟发车",
                    "action": "",
                }
            else:
                self.status = "interval"
                status_pool.interval_info[interval]["active"] = True  # 更改全局区间占用
                log_dict = {
                    "type": "info",
                    "message": f"{self.number}列车在{self.station}站发车,目前处于{self.interval}区间",
                    "action": "",
                }
        else:
            self.stop = 5  # 模拟列车掉头
            log_dict = {
                "type": "info",
                "message": f"{self.number}列车到达终点站{self.station},{self.number}准备返回",
                "action": "restart",
            }
        return log_dict

    def run(self, status_pool) -> list:
        """列车运行计算"""
        log_list: list = []

        log_list.append(
            {
                "type": "debug",
                "message": f"距离下一站的距离:{self.distance}m",
                "action": "",
            }
        )
        if self.status == "station":
            self.stop -= 1  # 停站状态，每刻停站时间-1
            if self.stop == 0:
                log_list.append(
                    self.__leave_station(status_pool)
                )  # 时间归零时调用离站函数

        elif self.status == "prepare":
            log_list.append(self.__check_set_off(status_pool))

        elif self.status == "interval":
            self.distance -= self.speed  # 行驶状态,每tick距离减一次速度
            if self.distance <= 0:
                log_list.append(self.__arrive_station(status_pool))

        return log_list


class StatusPool:
    def __init__(self, info, journey, train):
        self.train_list: list = []  # 存储列车实例
        self.used_number: list = []  # 标记已被使用的编号
        self.can_use_number: list = []  # 标记可使用的列车编号
        self.opposite_line_dict: dict = {}  # 取同线路对向车辆
        self.max_number: int = 0  # 最大允许同时存在的列车数
        self.line_dict: dict = {}  # 路线编号名称对应表，下方读取
        self.free_line: list = []  # 记录空闲线路,下方计算
        self.tick: int = 0  # 记录当前刻数

        self.train_info_list = info["train"]  # 记录列车编号以及对应信息
        for train_number in self.train_info_list:
            self.can_use_number.append(train_number["number"])  # 将编号加入可用列表

        self.line_info = journey["line"]  # 记载线路信息
        self.interval_info = journey["interval"]  # 记载区间信息
        self.train: dict = train

        self.line_dict = info["line_dict"]  # 映射表读取
        for k in self.line_dict.keys():
            self.free_line.append(k)  # 计算空闲线路

        # 计算对向线路表
        for a in self.free_line:
            for b in self.free_line:
                if a != b and a[:-1] == b[:-1]:
                    self.opposite_line_dict[a] = b
                    break

    def __create(self, train_type: str, train_number: str, line: str) -> Train:
        """创建列车实例"""
        for i in self.line_info:  # 循环路线列表
            if i["name"] == line:  # 确定路线
                _station_list = i["station"]  # 解析站点列表
                _station = _station_list[0]  # 取路线列表第一站为起始站
                if i["loop"]:
                    _loop = True
                else:
                    _loop = False
                break

        # 根据列车类型创建列车实例, 改用构造字典然后解包的方式创建，以此来提升可读性
        train_dict = {
            "seat": self.train[train_type]["carriage"],
            "speed": self.train[train_type]["speed"],
            "station_list": _station_list,
            "number": train_number,
            "station": _station,
            "status": "station",
            "type": train_type,
            "active": True,
            "loop": _loop,
            "line": line,
            "stop": 5,  # 始发站固定5分钟
        }

        return Train(**train_dict)

    def add_train(self, train_type: str, train_number: str, line: str) -> dict:
        """添加列车"""
        if (
            train_number not in self.used_number and train_number in self.can_use_number
        ):  # 判断列车编号是否可使用
            if len(self.used_number) <= self.max_number:  # 判断列车数是否抵达上限
                self.train_list.append(
                    self.__create(train_type, train_number, line)
                )  # 创建火车实例并添加到实例列表中
                self.used_number.append(train_number)  # 将编号加入已使用列表
                self.can_use_number.remove(train_number)  # 将编号从未使用列表中删除

                return {
                    "code": 200,
                    "message": f"成功添加编号为{train_number}的列车,类型为{train_type}",
                }  # 标识添加成功
            else:
                return {
                    "code": 400,
                    "message": f"无法添加新的列车,因为列车数已到达上限!",
                }
        else:
            return {
                "code": 400,
                "message": f"无法添加编号为{train_number}的列车,该编号可能已被使用!",
            }  # 标识创建失败

    def remove_train(self, train: Train):
        """移除列车实例"""
        number = train.number  # 将编号单独提出到内存
        line = train.line  # 将路线单独提出到内存
        self.free_line.append(line)  # 将线路加入空闲线路
        self.train_list.remove(train)  # 移除整个实例
        self.can_use_number.append(number)  # 编号加入可用队列
        self.used_number.remove(number)  # 编号移出不可用队列

    def restart_train(self, train: Train):
        train.line = self.opposite_line_dict[train.line]  # 取反向线路
        train.distance = self.interval_info[train.interval]["distance"]  # 取距离
        train.station_list.reverse()  # 倒转列表

    def train_run(self, status_pool):
        """批处理火车运行"""  # 此处run返回列表，格式为[{message:value,action:value}]
        message_list = []

        for i in self.train_list:
            log_list = i.run(status_pool)
            for log in log_list:
                message_list.append(log)  # 先将日志加入返回队列
                if log["action"] == "restart":
                    self.restart_train(i)

        return message_list


def random_train_number(status_pool: StatusPool) -> dict:
    """随机编号选取器，需传入当前状态机"""
    try:
        if len(status_pool.can_use_number) == 1:
            number = 0  # 当只有一个元素时，强制索引为0
        elif len(status_pool.can_use_number) == 0:
            return {
                "code": 400,
                "message": f"无法选取新的编号,因为没有空闲编号!",
            }  # 可用列表无编号时则直接返回
        else:
            number = (
                random.randint(0, len(status_pool.can_use_number)) - 1
            )  # 先随机选取索引,-1防止越界访问
    except Exception as e:
        return {"code": 400, "message": f"发生未知错误:{e}"}

    return {"code": 200, "message": status_pool.can_use_number[number]}


def random_line(status_pool: StatusPool) -> dict:
    """随机线路选取器，需传入当前状态机"""
    if len(status_pool.free_line) == 0:
        return {"code": 400, "message": "无法选取线路，因为当前没有空闲线路!"}
    elif len(status_pool.free_line) == 1:
        line = status_pool.free_line[0]  # 先保存数据
        status_pool.free_line.remove(line)  # 从空闲线路中移除
        return {"code": 200, "message": f"{line}"}
    else:
        number = random.randint(1, len(status_pool.free_line)) - 1  # -1防止越界访问
        line = status_pool.free_line[number]  # 先保存数据
        status_pool.free_line.remove(line)  # 从空闲线路中移除
        return {"code": 200, "message": f"{line}"}
