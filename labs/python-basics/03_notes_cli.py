"""W1 练习 3：命令行笔记本。

用法（实现后）：
    python 03_notes_cli.py add "列表推导式：用于生成新列表"
    python 03_notes_cli.py list
    python 03_notes_cli.py search 列表

要求见同目录 README.md 的「3. 03_notes_cli.py」。
"""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

DEFAULT_FILE = Path(__file__).resolve().parent / "data" / "notes.json"


def load_notes(path: Path) -> list[dict[str, str]]:
    """读取笔记；文件不存在就当空列表。"""
    if not path.exists():
        return []

    try:
        with path.open(encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as exc:
        print(f"错误：{path} 不是合法的 JSON（第 {exc.lineno} 行：{exc.msg}）")
        sys.exit(1)

    if not isinstance(data, list):
        print(f"错误：{path} 的顶层必须是 JSON 数组")
        sys.exit(1)

    return data


def save_notes(path: Path, notes: list[dict[str, str]]) -> None:
    """把笔记列表写回 JSON 文件。"""
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as f:
        json.dump(notes, f, ensure_ascii=False, indent=2)
        f.write("\n")


def add_note(path: Path, content: str) -> None:
    content = content.strip()
    if not content:
        print("错误：笔记内容不能为空")
        sys.exit(1)

    notes = load_notes(path)
    notes.append({
        "time": datetime.now().isoformat(timespec="seconds"),
        "content": content,
    })
    save_notes(path, notes)

    print(f"已添加：{content}")


def list_notes(path: Path) -> None:
    notes = load_notes(path)
    if not notes:
        print("还没有笔记。")
        return

    for i, note in enumerate(notes, start=1):
        print(f"{i}. [{note.get('time', '?')}] {note.get('content', '')}")


def search_notes(path: Path, keyword: str) -> None:
    notes = load_notes(path)
    needle = keyword.lower()

    matches = [
        note for note in notes
        if needle in str(note.get("content", "")).lower()
    ]

    if not matches:
        print("未找到匹配的笔记。")
        return

    for i, note in enumerate(matches, start=1):
        print(f"{i}. [{note.get('time', '?')}] {note.get('content', '')}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="一个极简的命令行笔记本")
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="添加一条笔记")
    p_add.add_argument("content", help="笔记内容")

    p_list = sub.add_parser("list", help="列出所有笔记")

    p_search = sub.add_parser("search", help="搜索笔记")
    p_search.add_argument("keyword", help="要搜索的关键词")

    # 三个子命令都能接收 --file
    for p in (p_add, p_list, p_search):
        p.add_argument(
            "--file",
            type=Path,
            default=DEFAULT_FILE,
            help="笔记数据文件（默认：data/notes.json）",
        )

    return parser


def main() -> None:
    args = build_parser().parse_args()

    if args.command == "add":
        add_note(args.file, args.content)
    elif args.command == "list":
        list_notes(args.file)
    else:
        search_notes(args.file, args.keyword)


if __name__ == "__main__":
    main()
