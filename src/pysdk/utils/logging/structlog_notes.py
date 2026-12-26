"""structlog 学习笔记（可直接运行，需要先安装 structlog）。

运行方式（任选其一）：
    uv run python -m pysdk.utils.logging.structlog_notes
    .venv/Scripts/python src/pysdk/utils/logging/structlog_notes.py    # Windows
    .venv/bin/python src/pysdk/utils/logging/structlog_notes.py        # macOS / Linux

structlog 和标准库 logging 的关系：
    - structlog 负责“产生结构化事件 + 处理管线（processors）”；
    - 输出可以交给 stdout，也可以交给标准库 logging 的 handler；
    - 写库/SDK 时同样只 get_logger(__name__)，把配置留给应用入口。
"""

from __future__ import annotations

import logging
import os
import sys
import tempfile
from pathlib import Path

import structlog

# Windows 下输出被重定向时避免中文乱码
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def title(text: str) -> None:
    print(f"\n{'=' * 62}\n{text}\n{'=' * 62}", flush=True)


def reset() -> None:
    """清理 structlog 和 root logging 的配置，让每个 demo 从干净状态开始。"""
    structlog.reset_defaults()
    root = logging.getLogger()
    for handler in root.handlers[:]:
        root.removeHandler(handler)
        handler.close()


def configure_dev() -> None:
    """开发环境推荐配置：彩色控制台、带时间和级别。"""
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,  # 自动合并 contextvars 里的字段
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="%H:%M:%S", utc=False),
            structlog.dev.ConsoleRenderer(colors=sys.stdout.isatty()),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(logging.DEBUG),
        logger_factory=structlog.PrintLoggerFactory(sys.stdout),
        cache_logger_on_first_use=True,
    )


def demo_default() -> None:
    title("1. 默认配置：事件名 + 键值对")
    reset()
    log = structlog.get_logger()
    log.info("user_login", user_id=42, plan="pro")
    log.warning("quota_low", remaining=3)
    print("第一个位置参数是事件名，其余关键字参数自动变成字段。")
    print("默认配置输出到 stdout，格式已经带时间、级别和键值对。")


def demo_dev_console() -> None:
    title("2. 开发环境：ConsoleRenderer（彩色、可读性好）")
    configure_dev()
    log = structlog.get_logger("shop.orders")
    log.debug("cache_miss", key="user:42")
    log.info("order_created", order_id="A100", amount=99.0)
    log.warning("stock_low", sku="SKU-1", left=2)
    print("终端是交互式的时候会带颜色；重定向到文件时 colors=False。")


def demo_json() -> None:
    title("3. 生产环境：JSONRenderer（一行一个 JSON）")
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso", utc=True),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.JSONRenderer(ensure_ascii=False),
        ],
        # INFO 以下直接丢弃；生产环境通常用 INFO 或 WARNING
        wrapper_class=structlog.make_filtering_bound_logger(logging.INFO),
        logger_factory=structlog.PrintLoggerFactory(sys.stdout),
        cache_logger_on_first_use=True,
    )
    log = structlog.get_logger("payment")
    log.info("payment_succeeded", order_id="A100", amount=99.0, currency="CNY")
    log.info("用户登录", user_id=42)
    print("每行都是完整 JSON：时间、级别、事件名、自定义字段都在里面。")
    print("这种格式适合 ELK / Loki / 云日志等采集系统。")


def demo_bound_and_context() -> None:
    title("4. 绑定上下文：bind / unbind / contextvars")
    configure_dev()
    log = structlog.get_logger("api")

    # bind 返回新的 logger，不会修改原来的 log
    request_log = log.bind(request_id="req-001", user_id=7)
    request_log.info("request_started", path="/orders")
    request_log.info("db_query", table="orders", rows=3)

    # 在已有上下文上继续叠加字段
    request_log.bind(step="payment").info("payment_started")

    # 去掉某个字段（同样返回新 logger）
    request_log.unbind("user_id").info("anonymous_request")

    # contextvars：在 asyncio / 线程池里自动携带上下文，不用层层传参
    structlog.contextvars.bind_contextvars(trace_id="trace-123")
    structlog.get_logger("worker").info("job_done", job="sync_orders")
    structlog.contextvars.clear_contextvars()
    print("contextvars 适合 Web 请求、异步任务这类“一次请求贯穿多个函数”的场景。")


def demo_levels() -> None:
    title("5. 级别过滤：make_filtering_bound_logger")
    structlog.configure(
        processors=[
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="%H:%M:%S", utc=False),
            structlog.dev.ConsoleRenderer(colors=sys.stdout.isatty()),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(logging.WARNING),
        logger_factory=structlog.PrintLoggerFactory(sys.stdout),
        cache_logger_on_first_use=True,
    )
    log = structlog.get_logger("levels")
    log.debug("不会输出：低于 WARNING")
    log.info("不会输出：低于 WARNING")
    log.warning("会输出：达到 WARNING")
    log.error("会输出：高于 WARNING")
    print("structlog 默认没有 logger 对象上的 setLevel，用 wrapper_class 统一控制。")


def demo_exception() -> None:
    title("6. 异常日志：log.exception 自带 traceback")
    configure_dev()
    log = structlog.get_logger("worker")
    try:
        {}["missing_key"]
    except KeyError:
        log.exception("task_failed", task_id="T-1")
    print("JSON 配置里需要 format_exc_info 处理器；ConsoleRenderer 会自动渲染异常。")


def demo_file() -> None:
    title("7. 写入文件：WriteLoggerFactory（JSON Lines）")
    with tempfile.TemporaryDirectory() as tmp:
        log_path = Path(tmp) / "app.jsonl"
        with log_path.open("w", encoding="utf-8") as fp:
            structlog.configure(
                processors=[
                    structlog.processors.add_log_level,
                    structlog.processors.TimeStamper(fmt="iso", utc=True),
                    structlog.processors.JSONRenderer(ensure_ascii=False),
                ],
                wrapper_class=structlog.make_filtering_bound_logger(logging.INFO),
                logger_factory=structlog.WriteLoggerFactory(file=fp),
                cache_logger_on_first_use=True,
            )
            log = structlog.get_logger("file")
            log.info("订单已创建", order_id="A100")
            log.error("库存不足", sku="SKU-1", left=0)
        print("文件内容：")
        print(log_path.read_text(encoding="utf-8"))
    print("每行一条 JSON（JSON Lines），文件被关闭后数据一定落盘。")


def demo_stdlib_integration() -> None:
    title("8. 进阶：与标准库 logging 集成（统一第三方库日志）")
    reset()

    shared_processors = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.processors.TimeStamper(fmt="iso", utc=True),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
    ]

    # structlog 产出的记录先经过 processors，再交给标准库 logging
    structlog.configure(
        processors=[
            *shared_processors,
            structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )

    # 标准库 logging 的 handler 统一做最终渲染；
    # foreign_pre_chain 让普通 logging 的记录也走同一套字段处理。
    formatter = structlog.stdlib.ProcessorFormatter(
        foreign_pre_chain=shared_processors,
        processors=[
            structlog.stdlib.ProcessorFormatter.remove_processors_meta,
            structlog.dev.ConsoleRenderer(colors=False),
        ],
    )
    root = logging.getLogger()
    root.setLevel(logging.INFO)
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)
    root.addHandler(handler)

    structlog.get_logger("myapp").info("来自 structlog 的日志", order_id="A1")
    logging.getLogger("thirdparty.lib").info("来自标准库 logging 的日志")
    print("这样第三方库（requests、urllib3 等）的日志和 structlog 日志格式完全一致。")


def configure(dev: bool) -> None:
    """按环境切换配置的推荐模板。"""
    shared_processors = [
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso", utc=True),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
    ]
    if dev:
        structlog.configure(
            processors=[
                *shared_processors,
                structlog.dev.ConsoleRenderer(colors=sys.stdout.isatty()),
            ],
            wrapper_class=structlog.make_filtering_bound_logger(logging.DEBUG),
            logger_factory=structlog.PrintLoggerFactory(sys.stdout),
            cache_logger_on_first_use=True,
        )
    else:
        structlog.configure(
            processors=[
                *shared_processors,
                structlog.processors.JSONRenderer(ensure_ascii=False),
            ],
            wrapper_class=structlog.make_filtering_bound_logger(logging.INFO),
            logger_factory=structlog.PrintLoggerFactory(sys.stdout),
            cache_logger_on_first_use=True,
        )


def demo_env_switch() -> None:
    title("9. 项目模板：按环境切换 dev / prod")
    reset()
    dev = os.getenv("APP_ENV", "dev") != "prod"
    configure(dev=dev)
    log = structlog.get_logger("app")
    log.debug("开发环境才看得到")
    log.info("config_loaded", env="dev" if dev else "prod", json_output=not dev)
    print("可以用 APP_ENV=prod 再运行一次本文件，观察输出变成 JSON。")


def demo_best_practices() -> None:
    title("10. 新手常见坑与最佳实践")
    tips = [
        "事件名用稳定的英文短语，如 order_created，而不是拼接一整句话。",
        "把变量放进关键字参数：log.info('order_created', order_id=oid)。",
        "不要把敏感信息（密码、token、完整手机号）放进日志字段。",
        "库里只 get_logger(__name__)，不要 configure()，把输出配置留给应用。",
        "生产环境固定输出 JSON，并加上服务名、版本号、trace_id 等字段。",
        "contextvars 要在请求结束时 clear，避免字段串到下一个请求。",
        "需要彩色开发和 JSON 生产两套行为时，用 processor 列表切换即可。",
    ]
    for tip in tips:
        print(" -", tip)


def main() -> None:
    demo_default()
    demo_dev_console()
    demo_json()
    demo_bound_and_context()
    demo_levels()
    demo_exception()
    demo_file()
    demo_stdlib_integration()
    demo_env_switch()
    demo_best_practices()


if __name__ == "__main__":
    main()
