# ai-transition-journal

> 前端工程师 → AI 应用工程（LLM / RAG / Agent 工程化）的 6 个月学习记录
>
> 周期：2026-12-21 → 2027-06-20 · 当前：Week 0（准备期） · 下一检查点：2027-01-03（C1）

这个仓库只记录可验证的学习证据：可以运行的代码、每周笔记、失败复盘和检查点评分。

“看完视频”不算完成；**能跑、能解释、能复现**才算。

## 现在就开始

1. 读 [第 1–2 周启动卡](docs/05-第1-2周启动卡.md)。
2. 在仓库根目录建 Python 虚拟环境（只做一次）：

   ```bash
   python3 --version        # 需要 3.12+
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. 第一周：读 Python 官方教程，完成 `labs/python-basics/` 的 5 个练习，填 `notes/w01.md`。
4. 第二周：读 API / httpx / asyncio 文档，完成 `labs/lab-0-llm-cli/`，填 `notes/w02.md`。

## 第 1–2 周检查单

### W1 · 2026-12-21 → 2026-12-27 · Python 基础

- [ ] Python 官方教程第 3–8、12 章；第 9 章只看最小语法
- [ ] 完成 `labs/python-basics/` 的 5 个练习
- [ ] `notes/w01.md` 有 bug 记录与 3 个 Python 概念
- [ ] 至少 3 次有意义的 commit

### W2 · 2026-12-28 → 2027-01-03 · HTTP / async + 流式 LLM CLI

- [ ] 按启动卡读 DeepSeek API、httpx、asyncio 文档
- [ ] `labs/lab-0-llm-cli/` 通过启动卡里的验收场景
- [ ] `notes/w02.md` 记录两个失败尝试和一个已知限制
- [ ] 2027-01-03：按 [进度检查表](docs/02-进度检查表.md) 完成 C1 自检

**这两周不做**：FastAPI、Pydantic、数据库、Docker、LangChain/LangGraph、RAG、向量库、数学/微调。从第 3 周开始再学。

## 仓库地图

```text
.
├── docs/                       # 6 个月计划、检查表、模板、调研依据、第 1–2 周启动卡
├── notes/                      # 起点自评 + w01.md / w02.md 等每周笔记与复盘
├── labs/
│   ├── python-basics/          # W1：5 个练习的占位文件 + 示例数据
│   └── lab-0-llm-cli/          # W2：流式多轮 LLM CLI 实验骨架
├── projects/                   # M3 起放旗舰项目
└── evals/                      # M3 起放评测集与评测报告
```

## 规划文档

| 文档 | 用途 |
|---|---|
| [学习计划总览](docs/README.md) | 6 个月计划概览和“立刻执行”清单 |
| [01 · 六个月学习计划](docs/01-六个月学习计划.md) | 能力矩阵、24 周逐周安排、Gate 标准、求职节奏 |
| [02 · 进度检查表](docs/02-进度检查表.md) | 12 个双周检查点、月度 Gate 评分表、每周复盘模板 |
| [03 · 项目输出模板](docs/03-项目输出模板.md) | README、评测报告、ADR、演示视频、面试自测 |
| [04 · 调研依据](docs/04-调研依据.md) | 2026-12-18 的 BOSS 岗位摘要与小红书笔记样本 |
| [05 · 第 1–2 周启动卡](docs/05-第1-2周启动卡.md) | 前两周的课程顺序、交付物与能力自测 |
| [06 · 第 1–2 周 B 站课程清单](docs/06-第1-2周B站课程筛选与观看清单.md) | B 站课程筛选依据、W1/W2 分 P 观看清单与数据局限 |
| [07 · 第 3–4 周任务卡](docs/07-第3-4周任务卡.md) | W3 FastAPI/SSE v0、W4 SQL 持久化 + Docker v1、测试与 Gate 01 验收 |

## 学习约定

- 每周投入 12–15 小时；每周至少 3 次有意义的 commit（如 `w01: add word frequency script`），不要只写 `update`。
- **计划更新即提交**：每次更新学习计划、周计划、课程清单或检查表后，当次就执行 `git add` → `git commit` → `git push origin main`，并附上 commit hash；不要留到周末批量提交。
- 每周日更新本周笔记和本 README 顶部的“当前阶段”；检查日可打 tag（如 `c1`）。
- 不提交 `.env`、API key、公司数据；`.env.example` 只放变量名。
- AI 是副驾驶，不是代考：先手写最小实现，再对照 AI 结果；每一行代码都要能解释。
- 卡住时先记录“报错原文 + 假设 + 已试过什么”，再求助；每个 bug 写进当周笔记。
