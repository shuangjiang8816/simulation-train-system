import abc
from typing import Literal, Self

from pydantic import BaseModel
from rezult import Err, Nothing, Ok, Option, Result, Some, panic

from .line import Interval, Line, Station
from .utils.derivers import Getattrs
from .utils import errors


type TrainType = Literal["small", "medium", "huge"]


class SimpleTrain(BaseModel, Getattrs[int | str]):
    """火车的基本类型"""

    line: Line
    """火车所在线路"""

    number: str
    """火车编号"""

    speed: int
    """火车当前速度"""

    type: TrainType
    """火车类型"""

    seat: ...  # TODO
    """火车当前座位"""

    def close(self) -> ClosedTrain:
        """将当前火车停运

        Returns:
            ClosedTrain: 被停运的火车
        """
        return ClosedTrain(train=self)


class Train(abc.ABC, BaseModel):
    train: SimpleTrain
    """火车本身"""

    @abc.abstractmethod
    def run(self) -> None:
        panic("not implemented yet")


class ClosedTrain(Train, Getattrs[SimpleTrain]):
    """停运的火车"""


class TrainAtStation(Train, Getattrs[SimpleTrain | Station | int]):
    """站内的火车"""

    current_station: Station
    """当前所在站"""

    stopped: int
    """已经停留的时间"""

    def next_interval(self) -> Result[Interval, errors.NextIntervalNotFound]:
        """列车即将驶入的区间

        Returns:
            Result[Interval, errors.NextIntervalNotFound]: 列车即将驶入的区间，未找到时说明区间不完整，返回错误
        """
        return self.train.line.interval_startswith(self.current_station).ok_or(
            errors.NextIntervalNotFound.from_train_at_station(self)
        )

    def leave(self) -> Result[Self | TrainAtPrepare | TrainAtInterval, errors.NextIntervalNotFound]:
        """火车离站，驶入区间

        Returns:
            Result[Self | TrainAtPrepare | TrainAtInterval, errors.NextIntervalNotFound]: 离站的火车，若区间列表为空，则返回 Err(对应的错误)。其中，返回
                - `Self`: 表示环线中，站内掉头后的火车
                - `TrainAtPrepare`: 表示区间被占用，正在等待状态的火车
                - `TrainAtInterval`: 表示成功驶离，进入区间的火车
        """
        if (not self.train.line.is_terminal(self.current_station)) or self.train.line.loop:
            match self.next_interval():
                case Ok(iv): interval = iv
                case Err(err): return Err(err)

            match interval.using:
                case Some(_):
                    return Ok(TrainAtPrepare(train=self.train, interval=interval))
                case Nothing():
                    return Ok(TrainAtInterval.from_interval(self, interval))
        else:
            self.stopped = 5
            return Ok(self)


class TrainAtInterval(Train, Getattrs[SimpleTrain | Interval | int]):
    """正在区间行驶的火车"""

    current_interval: Interval
    """当前所在区间"""

    remain_distance: int
    """当前区间剩余距离"""

    @classmethod
    def from_interval(cls, train: Train, interval: Interval) -> Self:
        """由区间创建在区间行驶的火车

        Args:
            train (Train): 原火车
            interval (Interval): 下一个区间

        Returns:
            Self: 在区间行驶的火车
        """
        return cls(train=train.train, current_interval=interval, remain_distance=interval.distance)


class TrainAtPrepare(Train, Getattrs[SimpleTrain | Interval]):
    """正在准备的火车"""

    interval: Interval
    """即将进入的区间"""

    def depart(self) -> Option[TrainAtInterval]:
        """尝试发车

        Returns:
            Option[TrainAtInterval]: 成功发车后驶入区间的火车，Nothing() 则代表发车失败
        """
        match self.interval.using:
            case Some(_): return Nothing()
            case Nothing():
                return Some(TrainAtInterval.from_interval(self, self.interval))


class TrainUsage(BaseModel):
    """火车使用情况"""

    running: list[Train]
    """所有正在运行的火车"""

    available: list[Train]
    """可用的火车"""

    @property
    def running_trains_number(self) -> list[str]:
        """所有正在运行的火车的编号"""
        return [train.train.number for train in self.running]

    @property
    def available_trains_number(self) -> list[str]:
        """所有正在运行的火车的编号"""
        return [train.train.number for train in self.available]

    def run_by_number(self, number: str) -> None:
        """将一个火车设为正在运行

        Args:
            number (str): 火车编号
        """
        index = self.available_trains_number.index(number)
        self.running.append(self.available.pop(index))


class StatusPool(BaseModel):
    train_usage: TrainUsage
    """火车使用情况"""

    lines: list[Line]
    """所有线路"""

    tick: int
    """当前刻数"""
