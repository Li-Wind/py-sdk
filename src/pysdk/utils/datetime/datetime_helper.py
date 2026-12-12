"""基于 pendulum 的日期时间工具。"""

from __future__ import annotations

import pendulum


class DatetimeHelper:
    """日期时间工具：持有一个默认时区，按固定格式输出日期时间。

    所有取值都基于 pendulum 实现，不使用标准库 datetime；时区在实例化时校验，
    传入不合法的时区会直接抛错。各取值方法都可以再传 ``timezone`` 覆盖默认时区，
    返回值都是可直接使用的字符串，例如 ``get_date()`` 返回 ``20261205``、
    ``get_datetime()`` 返回 ``20261205232947``。
    """

    DATE_FORMAT = "YYYYMMDD"
    TIME_FORMAT = "HHmmss"
    DATETIME_FORMAT = "YYYYMMDDHHmmss"
    TIMESTAMP_FORMAT = "YYYY-MM-DD[T]HH:mm:ss[.]SSSSSS[Z]"

    def __init__(self, timezone: str = "UTC") -> None:
        """创建实例并校验时区。

        Args:
            timezone: IANA 时区名，例如 ``Asia/Shanghai``、``UTC``。
        """
        self._timezone: pendulum.Timezone = pendulum.timezone(timezone)

    def _resolve_timezone(self, timezone: str | None) -> pendulum.Timezone:
        """返回本次调用使用的时区：显式传入优先，否则用实例时区。"""
        if timezone:
            return pendulum.timezone(timezone)

        return self.get_timezone()

    def get_timezone(self) -> pendulum.Timezone:
        """返回当前实例使用的时区对象，例如 ``Asia/Shanghai``。"""
        return self._timezone

    def get_date(self, timezone: str | None = None) -> str:
        """返回指定时区下的日期，例如 ``20261205``。

        Args:
            timezone: 时区名；不传则用实例时区。
        """
        moment = pendulum.now(self._resolve_timezone(timezone))

        return moment.date().format(self.DATE_FORMAT)

    def get_time(self, timezone: str | None = None) -> str:
        """返回指定时区下的时间，例如 ``232947``。

        Args:
            timezone: 时区名；不传则用实例时区。
        """
        moment = pendulum.now(self._resolve_timezone(timezone))

        return moment.time().format(self.TIME_FORMAT)

    def get_datetime(self, timezone: str | None = None) -> str:
        """返回指定时区下的日期时间，例如 ``20261205232947``。

        Args:
            timezone: 时区名；不传则用实例时区。
        """
        moment = pendulum.now(self._resolve_timezone(timezone))

        return moment.format(self.DATETIME_FORMAT)

    def get_timestamp(self) -> str:
        """返回 UTC 时间戳（ISO 8601，微秒精度），例如 ``2026-12-05T15:29:47.784540Z``。

        与实例时区无关，始终按 UTC 输出，可直接用于接口字段或日志。
        """
        return pendulum.now(pendulum.UTC).format(self.TIMESTAMP_FORMAT)

    def convert_timestamp_to_datetime(
        self, timestamp: str, timezone: str | None = None
    ) -> tuple[str, str]:
        """把 UTC 时间戳换成指定时区下的日期和时间。

        例如上海时区传入 ``2026-12-05T15:29:47.784540Z``，得到
        ``("20261205", "232947")``。

        Args:
            timestamp: ISO 8601 时间戳，通常来自 :meth:`get_timestamp`。
            timezone: 时区名；不传则用实例时区。

        Returns:
            指定时区下的日期（``YYYYMMDD``）和时间（``HHmmss``）。
        """
        moment = pendulum.parse(timestamp).in_timezone(self._resolve_timezone(timezone))

        return moment.format(self.DATE_FORMAT), moment.format(self.TIME_FORMAT)

    def convert_datetime_to_timestamp(
        self,
        date_text: str,
        time_text: str = "000000",
        timezone: str | None = None,
    ) -> str:
        """把指定时区下的日期和时间换成 UTC 时间戳。

        例如上海时区下传入 ``20240316`` 和 ``073005``，得到
        ``2024-03-16T23:30:05.000000Z``；不传时间则按当天零点处理。

        Args:
            date_text: 日期，格式 ``YYYYMMDD``。
            time_text: 时间，格式 ``HHmmss``，默认 ``000000``。
            timezone: 日期时间所在的时区名；不传则用实例时区。

        Returns:
            UTC 时间戳，格式为 ``YYYY-MM-DDTHH:mm:ss.ffffffZ``。
        """
        moment = pendulum.from_format(
            f"{date_text} {time_text}",
            f"{self.DATE_FORMAT} {self.TIME_FORMAT}",
            tz=self._resolve_timezone(timezone),
        )

        return moment.in_timezone("UTC").format(self.TIMESTAMP_FORMAT)
