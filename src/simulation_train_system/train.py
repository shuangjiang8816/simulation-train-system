from typing import Literal

from pydantic import BaseModel
from rezult import Err, Ok, Result

from .line import Interval, Line, Station
from .utils.derivers import Getattrs
from .utils import errors

type TrainType = Literal["small", "medium", "huge"]


class Train(BaseModel, Getattrs[int | str]):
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


class ClosedTrain(BaseModel, Getattrs[Train]):
    """停运的火车"""

    train: Train
    """被停运的火车"""


class TrainAtStation(Train):
    """站内的火车"""

    current_station: Station
    """当前所在站"""

    stopped: int
    """已经停留的时间"""

    speed = 0

    def next_interval(self) -> Result[Interval, errors.NextIntervalNotFound]:
        """列车即将驶入的区间

        Returns:
            Result[Interval, errors.NextIntervalNotFound]: 列车即将驶入的区间，未找到时说明区间不完整，返回错误
        """
        return self.line.interval_startswith(self.current_station).ok_or(
            errors.NextIntervalNotFound.from_train_at_station(self)
        )

    def leave(self):
        if (not self.line.is_terminal(self.current_station)) or self.line.loop:
            match self.next_interval():
                case Ok(iv): interval = iv
                case Err(err): return err
            
            # 区间态：非占用时 -> 区间态，占用时 -> 准备区间态
            # TODO
            raise NotImplementedError
