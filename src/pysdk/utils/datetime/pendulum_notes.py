"""pendulum 常用方法速查。

每个绑定是一条常用写法，变量名即用途。文件可以直接运行：
逐条执行示例来校验当前 pendulum 版本是否支持这些调用，但不会打印结果。

安装：uv add pendulum
运行：uv run pendulum_notes.py
"""

import datetime

import pendulum

# 创建
now = pendulum.now()  # 当前时间（本地时区）
now_in_utc = pendulum.now("UTC")  # 当前时间（指定时区）
start_of_today = pendulum.today("Asia/Shanghai")  # 今天 00:00:00
yesterday = pendulum.yesterday()
tomorrow = pendulum.tomorrow()
moment = pendulum.datetime(2024, 3, 15, 14, 30, tz="Asia/Shanghai")
date_value = pendulum.date(2024, 3, 15)
time_value = pendulum.time(14, 30)

# 从时间戳、标准库对象、字符串构造
from_timestamp = pendulum.from_timestamp(1704067200, tz="Asia/Shanghai")
standard_datetime = datetime.datetime(
    2024, 3, 15, 14, 30, tzinfo=datetime.timezone(datetime.timedelta(hours=8))
)
converted_moment = pendulum.instance(standard_datetime)
naive_moment = pendulum.naive(2024, 3, 15)
parsed_moment = pendulum.parse("2024-03-15 14:30", tz="Asia/Shanghai")
parsed_by_format = pendulum.from_format("15/03/2024", "DD/MM/YYYY")

# 时区
shanghai_moment = moment.in_timezone("Asia/Shanghai")
london_moment = moment.in_timezone("Europe/London")
timezone_name = moment.timezone_name
utc_offset = moment.utcoffset()
local_timezone = pendulum.local_timezone()

# 格式化
iso_text = moment.to_iso8601_string()
date_text = moment.to_date_string()
datetime_text = moment.to_datetime_string()
formatted_text = moment.format("YYYY-MM-DD HH:mm:ss")
localized_text = moment.format("dddd", locale="zh")

# 运算
next_day = moment.add(days=1)
next_month = moment.add(months=1)
previous_week = moment.subtract(weeks=1)
replaced_year = moment.replace(year=2025)
at_nine = moment.at(9, 0)
next_monday = moment.next(pendulum.MONDAY)

# 边界
start_of_month = moment.start_of("month")
end_of_month = moment.end_of("month")
first_of_quarter = moment.first_of("quarter")
last_of_quarter = moment.last_of("quarter")

# 属性
day_of_week = moment.day_of_week
week_of_year = moment.week_of_year
days_in_month = moment.days_in_month
is_leap_year = moment.is_leap_year()

# 差值
later_moment = pendulum.datetime(2024, 6, 1, tz="Asia/Shanghai")
difference = moment.diff(later_moment)
difference_in_days = difference.in_days()
difference_in_words = difference.in_words()
difference_for_humans = moment.diff_for_humans(later_moment, absolute=True)

# 区间与时长
time_interval = pendulum.interval(moment, later_moment)
interval_days = list(time_interval.range("days"))
time_duration = pendulum.duration(days=1, hours=2)
duration_in_words = time_duration.in_words()
