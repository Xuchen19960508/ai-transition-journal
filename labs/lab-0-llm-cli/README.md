# W2 · lab-0-llm-cli：流式多轮 LLM CLI

> 对应 [第 1–2 周启动卡](../../docs/05-第1-2周启动卡.md) 的第 2 周。
> 目标：**不用 OpenAI SDK**，直接用 `httpx` 向 OpenAI 兼容接口发 Chat Completions 请求，逐字流式打印回答并支持多轮对话。

## 运行方式

在仓库根目录执行：

```bash
source .venv/bin/activate
python -m pip install -r labs/lab-0-llm-cli/requirements.txt
cd labs/lab-0-llm-cli
cp .env.example .env
# 编辑 .env，填入真实 key（.env 已被 .gitignore 忽略）
python main.py
```

需要的环境变量见 [`.env.example`](.env.example)：`DEEPSEEK_API_KEY`、`LLM_BASE_URL`、`LLM_MODEL`。
不要硬编码 key，也不要把 `.env` 提交到 Git。使用其他 OpenAI 兼容服务时可改 `LLM_BASE_URL` 和 `LLM_MODEL`。

## 验收场景（全部通过才算完成）

- [ ] 从干净 checkout 创建 venv、安装依赖后，按 README 一条命令启动
- [ ] 输入一句问题，回答**逐字流式**出现，而不是等完整回答后一次打印
- [ ] 第二轮能引用第一轮内容（例如“再用一句话总结你刚才回答的第二点”）
- [ ] 输入 `/exit` 正常结束；Ctrl+C 优雅退出
- [ ] 不设 key 时显示“请在 .env 中设置 …”而不是堆栈
- [ ] 把 key 改错 / 断网 / 请求超时，各自能看到不同的可读错误；瞬时错误有上限地重试
- [ ] 每次调用后打印本次 `usage`，或把 token 数写进日志/笔记
- [ ] 最终更新本 README：运行方式、2 个失败尝试、1 个已知限制

## 建议实现顺序

1. 读取环境变量；missing key 时给出人话错误。
2. 先用 `httpx` 发一个**非流式**请求，能打印回复即可。
3. 改成 `stream=True`，逐行解析 `data:` 字段与 `[DONE]`，打印 `delta.content`。
4. 把历史 messages 带上，支持多轮；`/exit` 退出。
5. 处理非 2xx（401/403/400 不重试，429/5xx/网络错误按上限退避重试）、超时、Ctrl+C。
6. 记录 `usage`；填写 `../../notes/w02.md` 的请求记录与失败尝试。

## 完整参考实现

写完自己的版本后再对照：[`main_example.py`](main_example.py)。它不使用 OpenAI SDK，包含流式 SSE 解析、多轮 messages、`/exit` 与 `/clear`、Ctrl+C 优雅退出、缺 key / 401 / 超时 / 断网的可读错误、429+5xx 的最多 3 次退避重试，以及 `usage` 打印。

```bash
cd labs/lab-0-llm-cli
python main_example.py
```

使用同一份 `.env`；已用本地 mock SSE 服务验证流式输出、多轮历史、usage、401、429 重试和缺少 key 的提示。

## 最终完成时请补充到本 README

- 2 个失败尝试：现象 → 原因 → 修复
- 1 个已知限制
- 一条复制即可运行的示例（不含真实 key）

参考：[httpx 流式响应](https://www.python-httpx.org/quickstart/#streaming-responses) · [DeepSeek Chat Completions](https://api-docs.deepseek.com/zh-cn/api/create-chat-completion/)
