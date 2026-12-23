"""W1 练习 2：JSON 消息统计。

用法：
    python 02_message_stats.py data/messages.json
    python 02_message_stats.py data/messages.json --output summary.json

过滤规则：
- 只统计 role 为非空字符串的消息，role 去掉两端空白后计数；
- 不是对象、缺少 role、role 不是字符串或为空白：跳过，计入 skipped；
- content 为空也照常计数。

要求见同目录 README.md 的「2. 02_message_stats.py」。
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def summarize_messages(messages: list[Any]) -> dict[str, Any]:
    """统计每种 role 的数量，并报告被跳过的无效条目数。"""
    by_role: dict[str, int] = {}
    skipped = 0

    for item in messages:
        if not isinstance(item, dict):
            skipped += 1
            continue

        role = item.get("role")
        if not isinstance(role, str) or not role.strip():
            skipped += 1
            continue

        role = role.strip()
        by_role[role] = by_role.get(role, 0) + 1

    return {
        "total": len(messages),
        "by_role": dict(sorted(by_role.items())),
        "skipped": skipped,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="统计 JSON 消息中每个 role 的数量")
    parser.add_argument("file", type=Path, help="消息 JSON 文件（顶层是数组）")
    parser.add_argument(
        "--output",
        "-o",
        type=Path,
        help="把统计结果写到这个 JSON 文件；不指定则打印到终端",
    )
    args = parser.parse_args()
    path: Path = args.file

    if not path.is_file():
        parser.error(f"文件不存在或不是普通文件：{path}")

    try:
        with path.open(encoding="utf-8") as f:
            messages = json.load(f)
    except json.JSONDecodeError as exc:
        parser.error(f"{path} 不是合法的 JSON：{exc}")
    except (OSError, UnicodeDecodeError) as exc:
        parser.error(f"读取 {path} 失败：{exc}")

    if not isinstance(messages, list):
        parser.error("JSON 顶层必须是数组")

    summary = summarize_messages(messages)
    text = json.dumps(summary, ensure_ascii=False, indent=2) + "\n"

    if args.output is not None:
        try:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(text, encoding="utf-8")
        except OSError as exc:
            parser.error(f"写入 {args.output} 失败：{exc}")
        print(f"已写入：{args.output}")
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
