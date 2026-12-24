#!/usr/bin/env python3
"""W2 完整参考实现：用 httpx 调 OpenAI 兼容接口，流式输出 + 多轮对话。

这是学完后再对照的示例，不是要替代你先自己写。
运行方式：
    cd labs/lab-0-llm-cli
    cp .env.example .env   # 填 DEEPSEEK_API_KEY
    python main_example.py

需要的依赖见 requirements.txt：httpx、python-dotenv。
"""

from __future__ import annotations

import asyncio
import json
import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import httpx
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

SYSTEM_PROMPT = "你是一个耐心、准确的中文学习助手。回答尽量简洁，必要时分点说明。"
MAX_ATTEMPTS = 3
RETRY_STATUS_CODES = {429, 500, 502, 503, 504}
TIMEOUT = httpx.Timeout(connect=10.0, read=60.0, write=30.0, pool=10.0)


class LLMError(Exception):
    """可以直接展示给用户的错误。"""


class RetryableLLMError(LLMError):
    """值得再试一次的错误（限流、5xx、还没输出前的网络错误）。"""


@dataclass(frozen=True)
class Config:
    api_key: str
    base_url: str
    model: str


def get_config() -> Config:
    """从环境变量读配置；缺 key 时给出明确提示。"""
    api_key = os.environ.get("DEEPSEEK_API_KEY", "").strip()
    if not api_key:
        raise LLMError(
            "缺少 DEEPSEEK_API_KEY。请复制 .env.example 为 .env 并填入 key；"
            "也可以在终端临时 export DEEPSEEK_API_KEY=...。"
        )

    base_url = os.environ.get("LLM_BASE_URL", "https://api.deepseek.com").strip()
    model = os.environ.get("LLM_MODEL", "deepseek-chat").strip()
    if not base_url or not model:
        raise LLMError("LLM_BASE_URL 和 LLM_MODEL 不能为空，请检查 .env。")

    return Config(api_key=api_key, base_url=base_url.rstrip("/"), model=model)


def _error_detail(text: str) -> str:
    """从错误响应体里提取人能看懂的一小段信息。"""
    try:
        payload = json.loads(text)
    except (json.JSONDecodeError, TypeError):
        return " ".join(text.split())[:300] or "（没有错误详情）"

    if isinstance(payload, dict):
        error = payload.get("error")
        if isinstance(error, dict):
            message = error.get("message") or error.get("type")
            if message:
                return str(message)[:400]
        if payload.get("message"):
            return str(payload["message"])[:400]
    return json.dumps(payload, ensure_ascii=False)[:300]


def _network_error(exc: httpx.RequestError) -> RetryableLLMError:
    if isinstance(exc, httpx.TimeoutException):
        return RetryableLLMError(f"请求超时（{type(exc).__name__}）")
    if isinstance(exc, httpx.ConnectError):
        return RetryableLLMError("无法连接 API，请检查网络、代理或 LLM_BASE_URL。")
    return RetryableLLMError(f"网络请求失败：{type(exc).__name__}: {exc}")


async def _stream_once(
    client: httpx.AsyncClient,
    config: Config,
    messages: list[dict[str, str]],
) -> tuple[str, dict[str, Any] | None]:
    """发送一次流式请求。

    成功返回 (完整回答, usage)。调用期间会一边把增量内容写到 stdout。
    还没收到任何内容就失败 → 抛 RetryableLLMError；
    已经开始输出后断线 → 抛 LLMError，避免重试导致出现重复回答。
    """
    url = f"{config.base_url}/chat/completions"
    headers = {
        "Authorization": f"Bearer {config.api_key}",
        "Content-Type": "application/json",
    }
    payload: dict[str, Any] = {
        "model": config.model,
        "messages": messages,
        "stream": True,
        # 让流结束时多返回一块 usage；DeepSeek 和多数 OpenAI 兼容服务支持。
        "stream_options": {"include_usage": True},
    }

    parts: list[str] = []
    usage: dict[str, Any] | None = None
    printed_any = False

    try:
        async with client.stream("POST", url, headers=headers, json=payload) as response:
            if response.status_code >= 400:
                raw = (await response.aread()).decode("utf-8", errors="replace")
                detail = _error_detail(raw)
                message = f"API 返回 HTTP {response.status_code}：{detail}"
                if response.status_code in RETRY_STATUS_CODES:
                    raise RetryableLLMError(message)
                if response.status_code in (401, 403):
                    raise LLMError(
                        f"API key 无效或没有权限（HTTP {response.status_code}）。"
                        "请检查 .env 中的 DEEPSEEK_API_KEY。"
                    )
                raise LLMError(message)

            async for line in response.aiter_lines():
                line = line.strip()
                if not line or line.startswith(":"):
                    continue
                if not line.startswith("data:"):
                    continue

                raw_data = line[5:].strip()
                if not raw_data:
                    continue
                if raw_data == "[DONE]":
                    break

                try:
                    event = json.loads(raw_data)
                except json.JSONDecodeError as exc:
                    raise LLMError("无法解析服务端返回的 SSE 数据。") from exc

                if isinstance(event, dict) and event.get("error"):
                    error = event["error"]
                    detail = error.get("message") if isinstance(error, dict) else str(error)
                    raise LLMError(f"API 返回错误：{detail}")

                if isinstance(event, dict) and isinstance(event.get("usage"), dict):
                    usage = event["usage"]

                choices = event.get("choices") if isinstance(event, dict) else None
                if not choices:
                    continue

                delta = choices[0].get("delta") or {}
                content = delta.get("content") or ""
                if content:
                    sys.stdout.write(content)
                    sys.stdout.flush()
                    parts.append(content)
                    printed_any = True

        return "".join(parts), usage

    except httpx.RequestError as exc:
        if printed_any:
            raise LLMError(
                "回答传输中断：已经输出的内容不完整，本轮不会写入对话历史。"
            ) from exc
        raise _network_error(exc) from exc


async def stream_chat(
    client: httpx.AsyncClient,
    config: Config,
    messages: list[dict[str, str]],
) -> tuple[str, dict[str, Any] | None]:
    """给 _stream_once 加上有上限的退避重试。"""
    last_error: LLMError | None = None
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            return await _stream_once(client, config, messages)
        except RetryableLLMError as exc:
            last_error = exc
            if attempt == MAX_ATTEMPTS:
                break
            wait_seconds = min(2 ** (attempt - 1), 8)  # 1s、2s、4s…
            print(
                f"\n[请求失败：{exc}；{wait_seconds} 秒后重试"
                f"（{attempt}/{MAX_ATTEMPTS}）]",
                file=sys.stderr,
            )
            await asyncio.sleep(wait_seconds)

    raise LLMError(
        f"请求失败，已尝试 {MAX_ATTEMPTS} 次：{last_error}"
    )


def print_usage(usage: dict[str, Any] | None) -> None:
    if not usage:
        print("[usage] 服务端没有返回 usage")
        return
    prompt = usage.get("prompt_tokens", "?")
    completion = usage.get("completion_tokens", "?")
    total = usage.get("total_tokens", "?")
    print(f"[usage] prompt={prompt}, completion={completion}, total={total}")


async def main() -> None:
    try:
        config = get_config()
    except LLMError as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return

    # system 只放一次；之后每轮把 user 和 assistant 都追加进去。
    messages: list[dict[str, str]] = [
        {"role": "system", "content": SYSTEM_PROMPT},
    ]

    print(f"模型：{config.model}")
    print("输入 /exit 退出，输入 /clear 清空对话历史，Ctrl+C 也可退出。\n")

    try:
        async with httpx.AsyncClient(timeout=TIMEOUT) as client:
            while True:
                try:
                    user_input = input("你：").strip()
                except EOFError:
                    print("\n已退出。")
                    return
                except KeyboardInterrupt:
                    print("\n已退出。")
                    return

                if not user_input:
                    continue
                if user_input in {"/exit", "/quit"}:
                    print("再见。")
                    return
                if user_input == "/clear":
                    messages = messages[:1]
                    print("已清空对话历史。\n")
                    continue

                messages.append({"role": "user", "content": user_input})
                print("助手：", end="", flush=True)

                try:
                    answer, usage = await stream_chat(client, config, messages)
                except KeyboardInterrupt:
                    messages.pop()
                    print("\n已取消本次回答并退出。")
                    return
                except LLMError as exc:
                    messages.pop()  # 只移除本次没成功完成的 user 消息，历史保持原样
                    print(f"\n\n[错误] {exc}", file=sys.stderr)
                    continue

                print()  # 流式内容结束后换行
                messages.append({"role": "assistant", "content": answer})
                print_usage(usage)
                print()

    except KeyboardInterrupt:
        # 兜底：Ctrl+C 在别的位置发生时，也不要给用户一大段 traceback。
        print("\n已退出。")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n已退出。")
