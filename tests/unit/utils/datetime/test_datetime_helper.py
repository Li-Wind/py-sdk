"""DatetimeHelper 的单元测试。"""

import re

import pendulum
import pytest
from pendulum.tz.exceptions import InvalidTimezone

from pysdk.utils.datetime.datetime_helper import DatetimeHelper


@pytest.mark.parametrize("timezone_name", ["UTC", "Asia/Shanghai", "Europe/London"])
def test_get_timezone_returns_named_timezone(timezone_name: str) -> None:
    """传入合法时区名时，返回对应名称的时区对象。"""
    timezone = DatetimeHelper(timezone_name).get_timezone()

    assert isinstance(timezone, pendulum.Timezone)
    assert timezone.name == timezone_name


def test_get_timezone_defaults_to_utc() -> None:
    """未传时区时默认使用 UTC。"""
    assert DatetimeHelper().get_timezone().name == "UTC"


def test_get_timezone_rejects_invalid_timezone() -> None:
    """时区名不合法时，实例化阶段就抛出 InvalidTimezone。"""
    with pytest.raises(InvalidTimezone):
        DatetimeHelper("Not/AZone")


def test_get_date_returns_yyyymmdd() -> None:
    """返回 YYYYMMDD 格式的日期字符串。"""
    date_text = DatetimeHelper("Asia/Shanghai").get_date()

    assert isinstance(date_text, str)
    assert re.fullmatch(r"\d{8}", date_text)


def test_get_date_uses_instance_timezone(monkeypatch: pytest.MonkeyPatch) -> None:
    """按实例时区换算日期：同一时刻 UTC 还是 15 日，上海已经是 16 日。"""
    fixed_moment = pendulum.datetime(2024, 3, 15, 23, 30, tz="UTC")

    def fake_now(timezone: pendulum.Timezone | None = None) -> pendulum.DateTime:
        return fixed_moment.in_timezone(timezone or "UTC")

    monkeypatch.setattr(pendulum, "now", fake_now)

    assert DatetimeHelper("UTC").get_date() == "20240315"
    assert DatetimeHelper("Asia/Shanghai").get_date() == "20240316"


def test_get_time_returns_hhmmss() -> None:
    """返回 HHmmss 格式的时间字符串。"""
    time_text = DatetimeHelper("Asia/Shanghai").get_time()

    assert isinstance(time_text, str)
    assert re.fullmatch(r"\d{6}", time_text)


def test_get_time_uses_instance_timezone(monkeypatch: pytest.MonkeyPatch) -> None:
    """按实例时区换算时间：UTC 是 23:30，上海已经是次日 07:30。"""
    fixed_moment = pendulum.datetime(2024, 3, 15, 23, 30, tz="UTC")

    def fake_now(timezone: pendulum.Timezone | None = None) -> pendulum.DateTime:
        return fixed_moment.in_timezone(timezone or "UTC")

    monkeypatch.setattr(pendulum, "now", fake_now)

    assert DatetimeHelper("UTC").get_time() == "233000"
    assert DatetimeHelper("Asia/Shanghai").get_time() == "073000"


def test_get_datetime_returns_yyyymmddhhmmss() -> None:
    """返回 YYYYMMDDHHmmss 格式的日期时间字符串。"""
    datetime_text = DatetimeHelper("Asia/Shanghai").get_datetime()

    assert isinstance(datetime_text, str)
    assert re.fullmatch(r"\d{14}", datetime_text)


def test_get_datetime_uses_instance_timezone(monkeypatch: pytest.MonkeyPatch) -> None:
    """按实例时区换算日期时间：同一时刻 UTC 与上海相差 8 小时并跨天。"""
    fixed_moment = pendulum.datetime(2024, 3, 15, 23, 30, tz="UTC")

    def fake_now(timezone: pendulum.Timezone | None = None) -> pendulum.DateTime:
        return fixed_moment.in_timezone(timezone or "UTC")

    monkeypatch.setattr(pendulum, "now", fake_now)

    assert DatetimeHelper("UTC").get_datetime() == "20240315233000"
    assert DatetimeHelper("Asia/Shanghai").get_datetime() == "20240316073000"


def test_get_timestamp_returns_iso_utc_string() -> None:
    """返回带微秒的 YYYY-MM-DDTHH:mm:ss.ffffffZ 格式 UTC 时间戳。"""
    timestamp_text = DatetimeHelper("Asia/Shanghai").get_timestamp()

    assert isinstance(timestamp_text, str)
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{6}Z", timestamp_text)


def test_get_timestamp_ignores_instance_timezone(monkeypatch: pytest.MonkeyPatch) -> None:
    """时间戳固定按 UTC 输出，不随实例时区变化，且保留微秒。"""
    fixed_moment = pendulum.datetime(2024, 3, 15, 23, 30, 5, 123456, tz="UTC")

    def fake_now(timezone: pendulum.Timezone | None = None) -> pendulum.DateTime:
        return fixed_moment.in_timezone(timezone or "UTC")

    monkeypatch.setattr(pendulum, "now", fake_now)

    assert DatetimeHelper("UTC").get_timestamp() == "2024-03-15T23:30:05.123456Z"
    assert DatetimeHelper("Asia/Shanghai").get_timestamp() == "2024-03-15T23:30:05.123456Z"


def test_convert_timestamp_to_datetime_uses_instance_timezone() -> None:
    """UTC 时间戳按实例时区换算成日期和时间，跨天时日期也要跟着变。"""
    timestamp = "2024-03-15T23:30:05.123456Z"

    assert DatetimeHelper("UTC").convert_timestamp_to_datetime(timestamp) == (
        "20240315",
        "233005",
    )
    assert DatetimeHelper("Asia/Shanghai").convert_timestamp_to_datetime(timestamp) == (
        "20240316",
        "073005",
    )


def test_convert_datetime_to_timestamp_uses_instance_timezone() -> None:
    """实例时区下的日期和时间换算成同一个 UTC 时间戳。"""
    assert DatetimeHelper("UTC").convert_datetime_to_timestamp(
        "20240315", "233005"
    ) == "2024-03-15T23:30:05.000000Z"
    assert DatetimeHelper("Asia/Shanghai").convert_datetime_to_timestamp(
        "20240316", "073005"
    ) == "2024-03-15T23:30:05.000000Z"


def test_convert_datetime_to_timestamp_defaults_time_to_midnight() -> None:
    """不传时间时按当天零点处理。"""
    assert DatetimeHelper("Asia/Shanghai").convert_datetime_to_timestamp(
        "20240316"
    ) == "2024-03-15T16:00:00.000000Z"


def test_convert_datetime_to_timestamp_accepts_explicit_timezone() -> None:
    """显式传入时区时，按该时区解释日期时间，忽略实例时区。"""
    assert DatetimeHelper("UTC").convert_datetime_to_timestamp(
        "20240316", "073005", timezone="Asia/Shanghai"
    ) == "2024-03-15T23:30:05.000000Z"


def test_get_date_accepts_explicit_timezone(monkeypatch: pytest.MonkeyPatch) -> None:
    """传入时区时按该时区取日期，忽略实例时区。"""
    fixed_moment = pendulum.datetime(2024, 3, 15, 23, 30, tz="UTC")

    def fake_now(timezone: pendulum.Timezone | None = None) -> pendulum.DateTime:
        return fixed_moment.in_timezone(timezone or "UTC")

    monkeypatch.setattr(pendulum, "now", fake_now)

    assert DatetimeHelper("UTC").get_date(timezone="Asia/Shanghai") == "20240316"


def test_get_time_accepts_explicit_timezone(monkeypatch: pytest.MonkeyPatch) -> None:
    """传入时区时按该时区取时间，忽略实例时区。"""
    fixed_moment = pendulum.datetime(2024, 3, 15, 23, 30, tz="UTC")

    def fake_now(timezone: pendulum.Timezone | None = None) -> pendulum.DateTime:
        return fixed_moment.in_timezone(timezone or "UTC")

    monkeypatch.setattr(pendulum, "now", fake_now)

    assert DatetimeHelper("UTC").get_time(timezone="Asia/Shanghai") == "073000"


def test_get_datetime_accepts_explicit_timezone(monkeypatch: pytest.MonkeyPatch) -> None:
    """传入时区时按该时区取日期时间，忽略实例时区。"""
    fixed_moment = pendulum.datetime(2024, 3, 15, 23, 30, tz="UTC")

    def fake_now(timezone: pendulum.Timezone | None = None) -> pendulum.DateTime:
        return fixed_moment.in_timezone(timezone or "UTC")

    monkeypatch.setattr(pendulum, "now", fake_now)

    assert DatetimeHelper("UTC").get_datetime(timezone="Asia/Shanghai") == "20240316073000"


def test_convert_timestamp_to_datetime_accepts_explicit_timezone() -> None:
    """传入时区时按该时区输出日期和时间，忽略实例时区。"""
    assert DatetimeHelper("UTC").convert_timestamp_to_datetime(
        "2024-03-15T23:30:05.123456Z", timezone="Asia/Shanghai"
    ) == ("20240316", "073005")
