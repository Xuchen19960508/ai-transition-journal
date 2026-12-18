# W1 · Python 基础练习（5 个）

> 对应 [第 1–2 周启动卡](../../docs/05-第1-2周启动卡.md) 第 2 周之前的「第 1 周」。
> 这是待填的练习：5 个 `.py` 文件里只有题面和入口。**先自己写**，再对照文档/搜索结果。

## 环境与运行

在仓库根目录执行一次：

```bash
python3 --version          # 需要 3.12+
python3 -m venv .venv
source .venv/bin/activate
```

W1 的 5 个脚本只用标准库，不需要额外安装包。

## 五个任务

### 1. `01_word_frequency.py`

```bash
python 01_word_frequency.py data/sample.txt
```

- 读一个 `.txt` 文件，输出出现次数最多的 10 个“单词”和次数。
- 大小写、标点、什么算一个单词由你定；把规则写进 `notes/w01.md` 或在代码注释里说明。
- 文件不存在或为空时给出可读错误，不显示原始 traceback。
- 至少一个函数带类型标注。

### 2. `02_message_stats.py`

```bash
python 02_message_stats.py data/messages.json
# 可选：把结果写到文件
python 02_message_stats.py data/messages.json --output summary.json
```

- 读一个 JSON 数组，每项形如 `{"role": "...", "content": "..."}`。
- 按 `role` 统计数量；过滤规则（例如空 content、未知 role）由你决定并记录。
- 用 `json.load` / `json.dump` 做输入输出；JSON 损坏时给可读错误。
- 输出至少包含每个 role 的数量和一个总数。

### 3. `03_notes_cli.py`

```bash
python 03_notes_cli.py add "列表推导式：用于生成新列表"
python 03_notes_cli.py list
python 03_notes_cli.py search 列表
```

- 三个子命令：add / list / search；用 `argparse`。
- 数据存在 JSON 文件里（默认 `data/notes.json`，或自己定并用 `--file` 指定）。
- 文件不存在时能新建；文件损坏时给出清楚的错误。
- 每条笔记至少有时间、内容（其他字段你定）。

### 4. `04_rename_preview.py`

```bash
python 04_rename_preview.py .
```

- 用 `pathlib` 扫描目录，把准备如何重命名打印成一张“预演清单”。
- **只打印，不调用 `rename` / `move` / 写文件。**
- 扫描到的文件可能是目录或隐藏文件：跳过它们或单独说明，规则写清楚。

### 5. `05_trim_context.py`

```bash
python 05_trim_context.py data/messages.json 4
```

- 实现 `trim_messages(messages, keep_last)`：保留所有 system 消息，再保留最近 `keep_last` 条非 system 消息，结果按原来的相对顺序返回。
- 每条消息要么完整保留、要么完整丢弃，不要把 `content` 截成半句话。
- 输出 JSON；`keep_last <= 0` 时只保留 system 消息。

## 数据

- `data/sample.txt`：给词频统计用的示例文本。
- `data/messages.json`：给 JSON 消息统计和上下文裁剪用的示例消息。
- 需要测试异常时，可以自己另建临时文件，不要改坏这两份样例。

## 周日前检查

- [ ] 5 个脚本都能按上面的命令运行
- [ ] 至少一个脚本有函数和类型标注
- [ ] 试过异常路径（不存在、坏 JSON、空文件等），并得到可读错误
- [ ] `notes/w01.md` 有 bug 记录与 3 个概念
- [ ] 至少 3 次有意义的 commit
