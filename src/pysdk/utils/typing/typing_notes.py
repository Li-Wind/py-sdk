"""Python 类型提示速查（typing notes）。

每个例子都是一条可直接复制的写法；运行本文件不输出内容，只校验语法。
类型检查：uv run --with mypy mypy src/pysdk/utils/typing/typing_notes.py
"""

from collections.abc import Callable, Iterable, Iterator, Sequence
from typing import (
    Any,
    ClassVar,
    Final,
    Generic,
    Literal,
    Protocol,
    TypedDict,
    TypeVar,
    get_type_hints,
    overload,
)

# 基础类型
user_name: str = "alice"
retry_count: int = 3
is_ready: bool = True
ratio: float = 0.75
payload: bytes = b"{}"

# 容器
tags: list[str] = ["python", "typing"]
scores: dict[str, int] = {"alice": 90}
point: tuple[float, float] = (1.0, 2.0)
unique_ids: set[int] = {1, 2, 3}

# 可选与联合
nickname: str | None = None
identifier: int | str = 42


# 函数签名
def greet(name: str, times: int = 1) -> str:
    return f"hello {name} " * times


# 函数类型
uppercase: Callable[[str], str] = lambda text: text.upper()

# 任意类型（尽量少用，收窄之后再传递）
raw_value: Any = object()

# 字面量与常量
mode: Literal["r", "w", "a"] = "r"
MAX_RETRIES: Final[int] = 5

# 类型别名（PEP 695，3.12+）
type Pair = tuple[int, int]

# 泛型函数
T = TypeVar("T")


def first(items: Sequence[T]) -> T:
    return items[0]


# 泛型类
class Box(Generic[T]):
    value: T

    def __init__(self, value: T) -> None:
        self.value = value


# TypedDict：给字典定义固定字段
class UserRecord(TypedDict):
    id: int
    name: str
    email: str | None


# Protocol：结构化子类型，不要求显式继承
class HasLength(Protocol):
    def __len__(self) -> int: ...


def total_length(items: Iterable[HasLength]) -> int:
    return sum(len(item) for item in items)


# 重载：同一个函数按入参类型返回不同类型
@overload
def parse(value: str) -> str: ...


@overload
def parse(value: int) -> int: ...


def parse(value: str | int) -> str | int:
    return value


# 类属性
class Config:
    name: str
    debug: bool = False
    default_tags: ClassVar[list[str]] = []


# 生成器 / 迭代器
def count_up(limit: int) -> Iterator[int]:
    yield from range(limit)


# 运行时读取注解
greet_hints = get_type_hints(greet)
