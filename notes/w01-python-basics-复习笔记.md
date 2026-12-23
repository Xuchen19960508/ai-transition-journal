---
title: W1 · Python 基础复盘笔记
date: 2026-12-23
tags:
  - Python
  - W1
  - AI应用工程
---

# W1 · Python 基础复盘笔记

> 周期：2026-12-21 → 2026-12-27  
> 关键词：路径、JSON、命令行参数、时间、类型提示

## 一句话总结

这周不是背 Python 语法，而是能写出**能运行、能报错、能解释**的小脚本：从命令行拿参数，用 `pathlib` 找文件，用 `json` 读写数据，用字典计数，函数把逻辑拆清楚。

---

## 一、6 个标准库速查

| 库 | 用来做什么 | 必须会写 |
|---|---|---|
| `pathlib` | 路径与文件操作 | `BASE = Path(__file__).resolve().parent`；`p = BASE / "data" / "sample.txt"`；`p.exists()`、`p.is_file()`、`p.is_dir()`、`p.iterdir()`、`p.name`、`p.stem`、`p.suffix`、`p.with_name("x.txt")`、`p.stat().st_size` |
| `json` | JSON 与 Python 数据互转 | 读文件 `json.load(f)`；写文件 `json.dump(obj, f, ensure_ascii=False, indent=2)`；**字符串**用 `json.loads(text)` / `json.dumps(obj)`；坏 JSON 捕获 `json.JSONDecodeError` |
| `argparse` | 解析命令行参数，自动生成 `--help` | `parser = argparse.ArgumentParser(description="...")`；`parser.add_argument("file", type=Path)`；`parser.add_argument("--output", "-o", type=Path)`；`args = parser.parse_args()`；错误用 `parser.error("...")` |
| `datetime` | 获取当前时间 | `datetime.now().isoformat(timespec="seconds")` → `2026-12-23T15:22:34` |
| `sys` | 退出程序、写标准输出/错误 | `sys.exit(1)`；`sys.stdout.write(...)`；`print("错误：...", file=sys.stderr)` |
| `typing` | 类型提示 | `from typing import Any`；`list[dict[str, Any]]`；`dict[str, int]` |

### 1. 路径 + 文件

```python
from pathlib import Path

BASE = Path(__file__).resolve().parent
p = BASE / "data" / "sample.txt"

print(p.exists(), p.is_file(), p.name, p.stem, p.suffix)
for child in BASE.iterdir():
    print(child.name, "目录" if child.is_dir() else "文件")
```

- `Path(__file__).resolve().parent`：**当前脚本所在目录**，不是执行命令时的当前目录。
- `Path` 用 `/` 拼路径，不要用字符串 `+`。
- 读文本：`text = p.read_text(encoding="utf-8")`。
- 写文本：`p.write_text(text, encoding="utf-8")`。

### 2. JSON 读写

```python
import json

with open(path, encoding="utf-8") as f:
    data = json.load(f)

with open(out_path, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
```

- `load` 接文件对象，`loads` 接字符串；`dump` 写文件，`dumps` 返回字符串。
- `ensure_ascii=False`：中文直接显示，不转成 `\uXXXX`。
- 文件损坏：`except json.JSONDecodeError as exc:`，然后输出可读错误，**不要**把整段 traceback 甩给用户。

### 3. argparse 命令行参数

```python
import argparse
from pathlib import Path

parser = argparse.ArgumentParser(description="统计 JSON 消息中每个 role 的数量")
parser.add_argument("file", type=Path)
parser.add_argument("--output", "-o", type=Path)
args = parser.parse_args()

print(args.file, args.output)
```

子命令（`03_notes_cli.py` 用的就是它）：

```python
sub = parser.add_subparsers(dest="command", required=True)

p_add = sub.add_parser("add", help="添加一条笔记")
p_add.add_argument("content")

p_list = sub.add_parser("list", help="列出所有笔记")

# 每个子命令自己可以有选项；--file 要写在子命令后面
p_list.add_argument("--file", type=Path)
```

运行 `python 03_notes_cli.py add "内容" --file x.json` 后，`args.command == "add"`、`args.content == "内容"`。

- `ArgumentParser`：根解析器。
- `add_subparsers(dest="command", required=True)`：建子命令区；`required=True` 表示必须选 `add/list/search` 之一。
- `sub.add_parser("add")`：注册一个子命令，返回它自己的 parser。
- `parser.add_argument(...)`：声明位置参数或 `--file` 这种选项。
- `parser.error("...")`：打印用法和错误，自动以非零状态退出（不会出 traceback）。

### 4. 时间

```python
from datetime import datetime

now = datetime.now().isoformat(timespec="seconds")
# 2026-12-23T15:22:34
```

### 5. 字典计数 + 排序（高频）

```python
counts: dict[str, int] = {}
for word in words:
    counts[word] = counts.get(word, 0) + 1

top = sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:10]
```

- `counts.get(word, 0)`：有就取旧值，没有就从 0 开始。
- `-item[1]`：次数从高到低；次数相同按单词字母序。

### 6. 类型提示

```python
from typing import Any

def count_words(text: str) -> dict[str, int]: ...
def trim_messages(messages: list[dict[str, Any]], keep_last: int) -> list[dict[str, Any]]: ...
```

这是给人和工具看的提示，不会在运行时强制类型。

---

## 二、5 个作业各自在练什么

| 作业 | 核心知识 | 容易漏的点 |
|---|---|---|
| `01_word_frequency.py` | `pathlib`、`argparse`、字典计数、`sorted` | 按**单词**而不是字符计数；次数从 1 开始；读文件路径从参数来 |
| `02_message_stats.py` | `json.load/dump`、`argparse --output`、字典计数 | 路径不要写死；坏 JSON 给可读错误；必须有总数 |
| `03_notes_cli.py` | `argparse` 子命令、`json`、`datetime`、`Path` | `add/list/search` 三选一；`--file` 写在子命令后 |
| `04_rename_preview.py` | `pathlib.iterdir`、`name`/`stem`/`suffix`、`with_name` | **只打印不修改**；跳过隐藏项和目录；检测目标冲突 |
| `05_trim_context.py` | 列表过滤、`set`、索引顺序、`argparse` | 保留所有 system；保留最近 keep_last 条非 system；原顺序返回；每项完整保留 |

### 已修好的命令

在 `labs/python-basics/` 下：

```bash
python 01_word_frequency.py data/sample.txt
python 02_message_stats.py data/messages.json --output data/summary.json
python 03_notes_cli.py add "第一条笔记"
python 03_notes_cli.py list
python 03_notes_cli.py search 笔记
python 04_rename_preview.py .
python 05_trim_context.py data/messages.json 4
```

**01 的单词规则**：统一转小写，按空白切分，去掉每个词两端的标点符号，剩余非空片段算一个单词（数字也算）。`a: 4` 是样例文本的最高频词。

---

## 三、我这周真实踩过的坑

### 1. 计数总是少 1

- **现象**：单词只出现 1 次，结果却显示 0。
- **根因**：`else: statdict[word] = 0`。
- **修复**：统一用 `counts[word] = counts.get(word, 0) + 1`。
- **避免**：计数循环只写一个分支。

### 2. 明明按单词统计，结果变成按字符

- **现象**：结果里出现 `a`、`e`、`r` 单个字符。
- **根因**：`text.replace(" ", "")` 后 `for word in text`，是在遍历每个字符。
- **修复**：`for raw_word in text.lower().split():` 再处理每个词。

### 3. `error: the following arguments are required: command3`

- **现象**：运行 `python 03_notes_cli.py` 报错。
- **根因**：没有传子命令；而且之前 `add_subparsers(dest="command3")` 写错了名字。
- **修复**：当前代码是 `dest="command"`，运行时必须写 `add` / `list` / `search` 之一。
- **顺手记住**：`--file` 要写在子命令后面，比如：

```bash
python 03_notes_cli.py list --file data/notes.json
```

### 4. 路径写死，换目录就不能跑

- **现象**：`01`、`02` 之前只能用相对 `data/...`，换当前目录就找不到。
- **根因**：直接用相对路径，并且没接命令行参数。
- **修复**：用 `BASE = Path(__file__).resolve().parent`，命令行参数用 `type=Path` 接收。
- **注意**：`01` 不带参数时会默认读 `data/sample.txt`；`02` 必须传消息文件。

### 5. 遇到坏 JSON 时不要让程序裸崩

```python
try:
    with path.open(encoding="utf-8") as f:
        messages = json.load(f)
except json.JSONDecodeError as exc:
    parser.error(f"{path} 不是合法的 JSON：{exc}")
```

---

## 四、10 分钟自测

合上笔记，试着回答：

1. `json.load` 和 `json.loads` 的区别？
2. `Path(__file__).resolve().parent` 得到什么？为什么它比 `Path(".")` 更稳？
3. `ArgumentParser`、`add_subparsers`、`add_parser`、`add_argument` 分别做什么？
4. `parser.parse_args()` 之后，`args.command` 和 `args.content` 是哪来的？
5. 字典里 `x` 第一次出现，怎样计数？为什么不能写 `counts[x] = 0`？
6. `05_trim_context.py data/messages.json 4` 为什么输出 6 条？`keep_last=0` 保留什么？
7. `p.name`、`p.stem`、`p.suffix`、`p.with_name("x.txt")` 分别是什么？
8. `with open(...) as f:` 帮我们做了什么？

<details>
<summary>自测答案（点开核对）</summary>

1. `load` 从文件对象读，`loads` 从字符串读；`dump` 写到文件，`dumps` 返回字符串。
2. 脚本所在目录的绝对路径。它不受“从哪个目录运行命令”影响。
3. 根解析器 / 创建子命令区 / 注册子命令并返回子解析器 / 给解析器添加参数或选项。
4. `dest="command"` 存子命令名，`add_parser("add")` 后添加的 `content` 位置参数存到 `args.content`。
5. `counts[x] = counts.get(x, 0) + 1`。`= 0` 会把首次出现清零。
6. 样例共 8 条：2 条 system 全部保留；6 条非 system 里取最后 4 条，共 2 + 4 = 6 条。`keep_last=0` 只留 2 条 system。
7. 带扩展名文件名 / 去扩展名的文件名 / 扩展名（带点）/ 同目录下换成新文件名的 Path。
8. 退出 `with` 块时自动关闭文件，即使中途发生异常。

</details>

---

## 五、下一步（W2）

- 学 HTTP/JSON 基础、`httpx`、`async/await`、OpenAI 兼容的 Chat Completions 与流式响应。
- 交付 `lab-0-llm-cli`：多轮对话、流式输出、超时与重试。
- 本周错题全部改完再进入 W2；**每个作业至少自己重新打一遍**。
