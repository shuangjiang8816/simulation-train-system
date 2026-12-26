from typing import Self

from pydantic import BaseModel
from rezult import Nothing, Option

from ..train import TrainAtStation

from ..line import Interval, Station


class NextIntervalNotFound(BaseModel):
    """下一区间无法找到"""

    number: str
    """列车编号"""

    current_station: Station
    """当前所在站"""

    last_interval: Option[Interval] = Nothing()
    """刚刚驶过的区间"""

    @classmethod
    def from_train_at_station(cls, train: TrainAtStation) -> Self:
        """由到站火车自动构建错误

        Args:
            train (TrainAtStation): 到站的火车

        Returns:
            Self: 构建好的错误
        """
        return cls(
            number=train.train.number,
            current_station=train.current_station,
            last_interval=train.train.line.interval_endswith(train.current_station),
        )


class EmptyIntervalList(BaseModel):
    """空区间列表"""

    line_name: Option[str]
    """出现空区间的线路名"""
