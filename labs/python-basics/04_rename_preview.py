"""W1 练习 4：目录整理预演（只打印，不真的改名）。

规则：
- 只扫描指定目录的当前层，不递归；
- 跳过隐藏项（文件名以 . 开头）和目录；
- 文件名中的空白替换为 "_"，扩展名转小写；
- 仅打印 old -> new，不调用 rename / move，也不写文件。
"""

from __future__ import annotations

import argparse
from pathlib import Path


def make_new_name(old_name: str) -> str:
    p = Path(old_name)
    stem = "_".join(p.stem.split())
    suffix = p.suffix.lower()
    return f"{stem}{suffix}" if stem else p.name


def main() -> None:
    parser = argparse.ArgumentParser(description="重命名预演（不会改文件）")
    parser.add_argument(
        "directory",
        type=Path,
        nargs="?",
        default=Path("."),
        help="要扫描的目录（默认当前目录）",
    )
    args = parser.parse_args()

    directory: Path = args.directory
    if not directory.is_dir():
        parser.error(f"不是目录：{directory}")

    files = 0
    changed = 0
    hidden = 0
    dirs = 0

    print(f"预演目录：{directory.resolve()}")

    for path in sorted(directory.iterdir(), key=lambda p: p.name):
        if path.name.startswith("."):
            hidden += 1
            continue
        if path.is_dir():
            dirs += 1
            continue
        if not path.is_file():
            continue

        files += 1
        new_name = make_new_name(path.name)

        if new_name == path.name:
            print(f"  [不变] {path.name}")
            continue

        target = path.with_name(new_name)

        # macOS 默认大小写不敏感：仅改大小写时 target.exists() 也会是 True，
        # 因此用 samefile 排除“目标就是自己”的情况。
        if target.exists() and not target.samefile(path):
            print(f"  [冲突] {path.name} -> {new_name}（目标已存在，跳过）")
            continue

        changed += 1
        print(f"  [改名] {path.name} -> {new_name}")

    print(
        f"共 {files} 个普通文件，{changed} 个将改名；"
        f"跳过目录 {dirs} 个、隐藏项 {hidden} 个。"
    )
    print("这只是预演，没有修改任何文件。")


if __name__ == "__main__":
    main()