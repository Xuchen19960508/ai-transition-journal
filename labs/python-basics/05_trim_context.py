"""W1 练习 5：上下文裁剪。

用法（实现后）：
    python 05_trim_context.py data/messages.json 4

要求见同目录 README.md 的「5. 05_trim_context.py」。
"""

from typing import Any


def trim_messages(
    messages: list[dict[str, Any]], keep_last: int
) -> list[dict[str, Any]]:
    """保留所有 system 消息和最近 keep_last 条非 system 消息。"""
    raise NotImplementedError("TODO: 实现 W1 练习 5 的 trim_messages")


def main() -> None:
    raise NotImplementedError("TODO: 实现 W1 练习 5 的命令行入口")


if __name__ == "__main__":
    main()
