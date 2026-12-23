"""W1 练习 1：词频统计。

用法：
    python 01_word_frequency.py data/sample.txt

单词规则：
- 统一转小写，按空白切分；
- 去掉每个词两端的标点符号；
- 剩下的非空片段算一个“单词”（数字也算）。

要求见同目录 README.md 的「1. 01_word_frequency.py」。
"""

import argparse
import sys
from pathlib import Path

PUNCTUATION = ".,!?;:\"'()[]{}<>，。！？；：、（）【】《》"
DEFAULT_FILE = Path(__file__).resolve().parent / "data" / "sample.txt"


def count_words(text: str) -> dict[str, int]:
    """按文件顶部的规则统计每个单词出现的次数。"""
    counts: dict[str, int] = {}
    for raw_word in text.lower().split():
        word = raw_word.strip(PUNCTUATION)
        if word:
            counts[word] = counts.get(word, 0) + 1
    return counts


def top_words(counts: dict[str, int], n: int = 10) -> list[tuple[str, int]]:
    """按次数从高到低返回前 n 个单词；次数相同按字母序。"""
    return sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:n]


def main() -> None:
    parser = argparse.ArgumentParser(description="统计文本中出现次数最多的 10 个单词")
    parser.add_argument(
        "file",
        nargs="?",
        type=Path,
        default=DEFAULT_FILE,
        help="要读取的 .txt 文件（默认：data/sample.txt）",
    )
    args = parser.parse_args()
    path: Path = args.file

    if not path.exists():
        print(f"错误：文件不存在：{path}", file=sys.stderr)
        sys.exit(1)
    if not path.is_file():
        print(f"错误：不是文件：{path}", file=sys.stderr)
        sys.exit(1)

    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"错误：读取 {path} 失败：{exc}", file=sys.stderr)
        sys.exit(1)

    if not text.strip():
        print(f"错误：文件为空：{path}", file=sys.stderr)
        sys.exit(1)

    counts = count_words(text)
    if not counts:
        print("没有可统计的单词。")
        return

    print("频次出现最多的十个单词：")
    for word, count in top_words(counts):
        print(f"{word}: {count}")


if __name__ == "__main__":
    main()
