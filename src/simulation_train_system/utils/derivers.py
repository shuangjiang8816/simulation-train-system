from collections.abc import Iterable
from warnings import deprecated

from rezult import Nothing, Option, Some


NOTHING = sentinel("NOTHING")


class Getattrs[T]:
    def getattrs(self, fields: Iterable[str]) -> dict[str, Option[T]]:
        """一次性获取多个字段所对应的值

        Args:
            fields (Iterable[str]): 需求的字段

        Returns:
            dict[str, Option[T]]: 字段: 字段值，其中当字段存在时，字段值为 Some(字段值)，否则为 Nothing()
        """
        return {
            field: (
                Nothing()
                if (val:=getattr(self, field, NOTHING)) is NOTHING
                else Some(val)
            )
            for field in fields
        }

    @deprecated("在 v2 中，不完善的 `package` 已被弃用，请使用 `getattrs`")
    def package(self, need_list: list[str]) -> dict[str, T]:
        return {field: getattr(self, field) for field in need_list}
