"""W1 练习 5：上下文裁剪。

用法：
    python 05_trim_context.py data/messages.json 4
"""

import argparse
import json
import sys
from typing import Any


def trim_messages(
    messages: list[dict[str, Any]], keep_last: int
) -> list[dict[str, Any]]:
    """保留所有 system 消息和最近 keep_last 条非 system 消息。"""
    if keep_last <= 0:
        return [msg for msg in messages if msg.get("role") == "system"]

    # 找出所有非 system 消息的下标，取最后 keep_last 个
    non_system_indices = [
        i for i, msg in enumerate(messages) if msg.get("role") != "system"
    ]
    keep_indices = set(non_system_indices[-keep_last:])

    # 再按原来的顺序过滤
    return [
        msg
        for i, msg in enumerate(messages)
        if msg.get("role") == "system" or i in keep_indices
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description="裁剪上下文消息")
    parser.add_argument("input_file", help="messages JSON 文件")
    parser.add_argument("keep_last", type=int, help="保留最近多少条非 system 消息")
    args = parser.parse_args()

    try:
        with open(args.input_file, encoding="utf-8") as f:
            messages = json.load(f)
    except (OSError, json.JSONDecodeError) as exc:
        parser.error(f"读取 {args.input_file} 失败：{exc}")

    if not isinstance(messages, list):
        parser.error("JSON 顶层必须是数组")

    kept = trim_messages(messages, args.keep_last)
    json.dump(kept, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()