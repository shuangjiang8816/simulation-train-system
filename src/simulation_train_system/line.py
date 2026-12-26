from typing import Any, Self

from pydantic import BaseModel, ValidationError, field_validator
from rezult import Err, Nothing, Ok, Option, Result, Some

from .train import Train
from .utils.derivers import Getattrs
from .utils.errors import EmptyIntervalList


class Station(BaseModel, Getattrs[str]):
    """一个火车站"""

    name: str
    """站名"""

    location: str
    """站所在地"""


class Interval(BaseModel, Getattrs[Station]):
    """一个区间"""

    start: Station
    """区间起点站"""

    end: Station
    """区间终点站"""

    distance: int
    """区间长度"""

    using: Option[Train] = Nothing()
    """当前占用此区间的火车，Nothing() 为无占用"""


class Line(BaseModel, Getattrs[str | list[Interval] | bool]):
    """一条线路
    
    注意：**请务必使用 `Line.new` 方法创建线路，而不是直接实例化！**
    """
    
    name: str
    """线路名"""

    intervals: list[Interval]
    """途径区间列表"""

    loop: bool
    """是否是环线"""

    reverse: bool
    """是否为反向线"""

    # ====
    # 验证
    # ====

    @field_validator("intervals")
    @classmethod
    def ensure_name(cls, intervals: list[Interval]) -> list[Interval]:
        if not intervals:
            raise ValidationError
        return intervals

    # =========
    # 新建与构造
    # =========

    @classmethod
    def new(cls, *, name: str, intervals: list[Interval], loop: bool, reverse: bool) -> Result[Self, EmptyIntervalList]:
        """新建一条线路

        Args:
            name (str): 线路名
            intervals (list[Interval]): 途径区间列表
            loop (bool): 是否是环线
            reverse (bool): 是否为反向线

        Returns:
            Result[Self, EmptyIntervalList]: 新建的线路
        """
        if not intervals:
            return Err(EmptyIntervalList(line_name=Some(name)))
        return Ok(cls(name=name, intervals=intervals, loop=loop, reverse=reverse))

    # ==============
    # 序列 / 反序列化
    # ==============

    @classmethod
    def from_dict(cls, src: dict[str, Any]) -> Result[Self, EmptyIntervalList | Exception]:
        """从字典反序列化为线路

        Args:
            src (dict[str, Any]): 线路字典

        Returns:
            Result[Self, EmptyIntervalList | Exception]: 反序列化的线路，EmptyIntervalList 代表出现了空区间列表，Exception 则为反序列化中遇到的其他异常
        """
        try:
            return Ok(cls.model_validate(src))
        except ValidationError:
            return Err(EmptyIntervalList(line_name=Nothing()))
        except Exception as e:
            return Err(e)

    def to_dict(self) -> dict[str, Any]:
        """序列化线路为字典

        Returns:
            dict[str, Any]: 线路字典
        """
        return self.model_dump()

    # =======
    # 区间操作
    # =======

    @property
    def interval_starts(self) -> list[Station]:
        """所有区间的起始站"""
        return [interval.start for interval in self.intervals]

    def interval_starts_index(self, station: Station) -> Option[int]:
        """一个站所在区间在区间列表中的索引（当此站在区间开头时，视为在此区间内）

        Args:
            station (Station): 要寻找的站

        Returns:
            Option[int]: 其所在区间的索引，值为 Nothing() 时表示未找到
        """
        return (
            Some(self.interval_starts.index(station))
            if station in self.interval_starts
            else Nothing()
        )

    def interval_startswith(self, station: Station) -> Option[Interval]:
        """获取一个以指定站点开头的区间

        Args:
            station (Station): 开头的站点

        Returns:
            Option[Interval]: 其所在区间的，值为 Nothing() 时表示未找到
        """
        match self.interval_starts_index(station):
            case Some(index): return Some(self.intervals[index])
            case _: return Nothing()

    @property
    def interval_ends(self) -> list[Station]:
        """所有区间的结尾站"""
        return [interval.end for interval in self.intervals]

    def interval_ends_index(self, station: Station) -> Option[int]:
        """一个站所在区间在区间列表中的索引（当此站在区间结尾时，视为在此区间内）

        Args:
            station (Station): 要寻找的站

        Returns:
            Option[int]: 其所在区间的索引，值为 Nothing() 时表示未找到
        """
        return (
            Some(self.interval_ends.index(station))
            if station in self.interval_ends
            else Nothing()
        )

    def interval_endswith(self, station: Station) -> Option[Interval]:
        """获取一个以指定站点结尾的区间

        Args:
            station (Station): 结尾的站点

        Returns:
            Option[Interval]: 其所在区间的，值为 Nothing() 时表示未找到
        """
        match self.interval_starts_index(station):
            case Some(index): return Some(self.intervals[index])
            case Nothing(): return Nothing()

    def is_terminal(self, station: Station) -> bool:
        return self.interval_ends[-1] == station
