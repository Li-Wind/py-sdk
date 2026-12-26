"""Python 标准库 logging 学习笔记（可直接运行，无第三方依赖）。

运行方式（任选其一）：
    uv run python -m pysdk.utils.logging.logging_notes
    .venv/Scripts/python src/pysdk/utils/logging/logging_notes.py    # Windows
    .venv/bin/python src/pysdk/utils/logging/logging_notes.py        # macOS / Linux

说明：每个 demo 互不干扰；时间、行号等输出每次略有不同，属于正常现象。
"""

from __future__ import annotations

import logging
import logging.config
import sys
import tempfile
from logging.handlers import RotatingFileHandler
from pathlib import Path

# Windows 下输出被重定向时避免中文乱码
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

DEFAULT_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
DEFAULT_DATEFMT = "%H:%M:%S"


def title(text: str) -> None:
    print(f"\n{'=' * 62}\n{text}\n{'=' * 62}", flush=True)


def make_logger(
    name: str,
    level: int = logging.INFO,
    fmt: str = DEFAULT_FORMAT,
) -> logging.Logger:
    """创建一个只属于自己的 logger，避免各个 demo 之间互相影响。"""
    logger = logging.getLogger(name)
    logger.setLevel(level)
    logger.propagate = False  # 不把日志继续交给 root，避免重复输出
    for old in logger.handlers[:]:
        logger.removeHandler(old)
        old.close()
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter(fmt, datefmt=DEFAULT_DATEFMT))
    logger.addHandler(handler)
    return logger


def demo_basic_config() -> None:
    title("1. 最小可用：basicConfig + 5 个日志级别")
    logging.basicConfig(
        level=logging.DEBUG,
        format=DEFAULT_FORMAT,
        datefmt=DEFAULT_DATEFMT,
        stream=sys.stdout,  # 默认是 stderr，示例里放 stdout 让输出顺序更直观
    )
    log = logging.getLogger("demo.basic")

    log.debug("DEBUG：开发排查问题时才关心的细节")
    log.info("INFO：程序正常运行的普通信息")
    log.warning("WARNING：需要注意，但程序还能继续跑")
    log.error("ERROR：某个操作失败了")
    log.critical("CRITICAL：严重错误，程序可能无法继续")

    # level 是“最低输出级别”，低于它的记录会被直接丢弃。
    log.info("当前有效级别：%s", logging.getLevelName(log.getEffectiveLevel()))
    print("注意：basicConfig 只在 root 还没有 handler 时生效，重复调用不会改格式。")


def demo_format_fields() -> None:
    title("2. 格式化字段：时间、模块、函数、行号、线程……")
    fmt = (
        "%(asctime)s [%(levelname)s] %(name)s "
        "%(funcName)s:%(lineno)d %(threadName)s -> %(message)s"
    )
    log = make_logger("demo.format", logging.DEBUG, fmt)

    def handle_order() -> None:
        log.info("处理订单：这里能看到函数名和行号")

    handle_order()
    print(
        "常用字段：asctime time levelname name message "
        "filename funcName lineno process threadName"
    )


def demo_lazy_format() -> None:
    title("3. 参数化日志：为什么推荐 %s 而不是 f-string")
    log = make_logger("demo.format.args")
    user, count = "小明", 3

    # 推荐：传参，logging 只在真正需要输出时才格式化
    log.info("用户 %s 有 %d 条未读消息", user, count)

    # 也能用，但 f-string 在调用前就已经拼接好了字符串
    log.info(f"用户 {user} 有 {count} 条未读消息")

    # 这条被级别过滤掉，且没有发生字符串拼接
    log.debug("用户 %s 有 %d 条未读消息", user, count)
    print("级别被过滤时，参数化写法几乎没有额外开销。")


def demo_hierarchy() -> None:
    title("4. logger 层级与 propagate：日志为什么没输出 / 输出两次")
    parent = make_logger("shop", logging.INFO)

    # 点号分层：shop.order 的父 logger 是 shop
    child = logging.getLogger("shop.order")
    child.setLevel(logging.NOTSET)  # NOTSET = 继承父级级别
    child.info("子 logger 冒泡到父 logger 的 handler，只输出一次")
    child.debug("父级是 INFO，这条 DEBUG 被过滤，不会输出")

    # 如果父子都挂了 handler 且 propagate=True，同一句日志会输出两次
    child.propagate = False
    child.addHandler(parent.handlers[0])
    child.info("父子各挂一个 handler 时，记得设置 propagate=False")
    print("层级查找顺序：shop.order -> shop -> root。")


def demo_file_and_rotation() -> None:
    title("5. 写文件与按大小轮转：FileHandler / RotatingFileHandler")
    with tempfile.TemporaryDirectory() as tmp:
        log_path = Path(tmp) / "app.log"
        log = logging.getLogger("demo.file")
        log.setLevel(logging.INFO)
        log.propagate = False

        # maxBytes：单个文件上限；backupCount：最多保留几个历史文件
        handler = RotatingFileHandler(
            log_path, maxBytes=300, backupCount=2, encoding="utf-8"
        )
        handler.setFormatter(
            logging.Formatter("%(asctime)s %(levelname)s %(message)s")
        )
        log.addHandler(handler)

        for i in range(20):
            log.info("第 %02d 条日志：写长一点，方便观察文件轮转", i)

        handler.close()
        log.removeHandler(handler)

        print("目录内容：", sorted(p.name for p in Path(tmp).iterdir()))
        for path in sorted(Path(tmp).iterdir()):
            print(f"  {path.name} ({path.stat().st_size} bytes)")
        last_line = (
            (Path(tmp) / "app.log").read_text(encoding="utf-8").strip().splitlines()[-1]
        )
        print("当前文件最后一行：", last_line)


def demo_exception() -> None:
    title("6. 记录异常：logger.exception 自动附带 traceback")
    log = make_logger("demo.exception")
    try:
        1 / 0
    except ZeroDivisionError:
        # 等价于 logger.error(..., exc_info=True)，只能在 except 块里用
        log.exception("计算失败，但程序继续运行")

    log.error("只有一条错误消息，没有异常栈")
    print("排查线上问题时，logger.exception() 通常比 print 异常信息可靠得多。")


def demo_extra() -> None:
    title("7. 附加结构化字段：extra 参数")
    fmt = "%(asctime)s %(levelname)s user_id=%(user_id)s ip=%(ip)s %(message)s"
    log = make_logger("demo.extra", fmt=fmt)
    log.info("用户登录成功", extra={"user_id": 42, "ip": "10.0.0.8"})
    log.info("用户下单", extra={"user_id": 42, "ip": "10.0.0.8"})
    print(
        "extra 的 key 会变成 LogRecord 属性，可在 format 中使用；"
        "levelname、message 等是保留字段，不能占用。"
    )


def demo_dict_config() -> None:
    title("8. 生产常用：dictConfig 集中配置（控制台 + 文件）")
    with tempfile.TemporaryDirectory() as tmp:
        log_path = Path(tmp) / "app.log"
        config = {
            "version": 1,
            # 不要让配置顺手把已经存在的第三方 logger 静音
            "disable_existing_loggers": False,
            "formatters": {
                "standard": {
                    "format": "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
                    "datefmt": "%H:%M:%S",
                }
            },
            "handlers": {
                "console": {
                    "class": "logging.StreamHandler",
                    "formatter": "standard",
                    "stream": "ext://sys.stdout",
                },
                "file": {
                    "class": "logging.FileHandler",
                    "formatter": "standard",
                    "filename": str(log_path),
                    "encoding": "utf-8",
                },
            },
            "loggers": {
                "demo.dict": {
                    "level": "DEBUG",
                    "handlers": ["console", "file"],
                    "propagate": False,
                }
            },
            "root": {"level": "WARNING", "handlers": ["console"]},
        }
        logging.config.dictConfig(config)

        log = logging.getLogger("demo.dict")
        log.debug("DEBUG 也会写入文件")
        log.info("INFO 同时输出到控制台和文件")

        for handler in log.handlers[:]:
            handler.flush()
        print("文件内容：")
        print(log_path.read_text(encoding="utf-8"))

        # 释放文件句柄，否则 Windows 上临时目录可能删不掉
        for handler in log.handlers[:]:
            log.removeHandler(handler)
            handler.close()
    print("真实项目里，这份 dict 通常放在 settings 或 YAML/TOML 中，由入口统一加载。")


def demo_library_vs_app() -> None:
    title("9. 库代码 vs 应用代码：职责怎么分（SDK 场景重点）")
    # 应用侧：在入口处决定日志去哪里、什么级别
    app_log = make_logger("demo.app", logging.INFO)

    # 库侧：只拿 logger，不配置 handler
    lib_log = logging.getLogger("demo.app.mylib")
    lib_log.addHandler(logging.NullHandler())  # 没人配置日志时安静地丢弃
    lib_log.info("库内部日志：冒泡到应用配置的 handler 后输出")

    print("规则 1：库/SDK 里只写 logging.getLogger(__name__)，不要 basicConfig。")
    print("规则 2：应用在 main/CLI 入口统一配置日志。")
    print("规则 3：想压低第三方库的日志：")
    print("        logging.getLogger('urllib3').setLevel(logging.WARNING)")
    print("规则 4：库可以加 NullHandler，避免使用方没配日志时报错。")
    _ = app_log  # 本 demo 里父 logger 用于接收冒泡


def demo_pitfalls() -> None:
    title("10. 新手常见坑")
    tips = [
        "basicConfig 只生效一次；测试或多次初始化时用 force=True 重建。",
        "logger 级别和 handler 级别都会过滤，两者取更严格的那个。",
        "日志重复输出：通常是父子 logger 都挂了 handler 且 propagate=True。",
        "不要用 print 打日志：没有级别、时间、模块信息，也无法统一收集。",
        "不要把密码、token、完整身份证号等敏感信息写进日志。",
        "日志里用 %s 传参，既省性能，也避免把用户输入当成格式串。",
        "多进程写同一个文件会互相覆盖，生产环境考虑按进程分文件或集中采集。",
    ]
    for tip in tips:
        print(" -", tip)


def main() -> None:
    demo_basic_config()
    demo_format_fields()
    demo_lazy_format()
    demo_hierarchy()
    demo_file_and_rotation()
    demo_exception()
    demo_extra()
    demo_dict_config()
    demo_library_vs_app()
    demo_pitfalls()


if __name__ == "__main__":
    main()
