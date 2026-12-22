"""一个最小但可复用的工具调用 Agent。"""

import json
import logging
import os
import sys

from openai import OpenAI

import tools

logger = logging.getLogger("mini_agent")

SYSTEM_PROMPT = "你是一个会使用工具的助手。回答要简洁、准确。"
MODEL = os.environ.get("DEEPSEEK_MODEL", "deepseek-chat")
MAX_STEPS = 8


def setup_logging():
    logging.basicConfig(
        level=os.environ.get("LOG_LEVEL", "INFO"),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )


def run_tool(name, args):
    fn = tools.TOOLS.get(name)
    if fn is None:
        return f"错误：没有名为 {name} 的工具"
    try:
        return str(fn(**args))
    except Exception as exc:
        logger.exception("工具执行失败: %s", name)
        return f"错误：工具 {name} 执行失败: {exc}"


def ask(client, messages, user_text):
    messages.append({"role": "user", "content": user_text})
    for _ in range(MAX_STEPS):
        try:
            resp = client.chat.completions.create(
                model=MODEL, messages=messages, tools=tools.tool_specs
            )
        except Exception as exc:
            logger.exception("调用模型失败")
            print("调用模型失败：", exc)
            return None

        msg = resp.choices[0].message
        messages.append(msg)
        if not msg.tool_calls:
            print("助手:", msg.content)
            return msg.content

        for call in msg.tool_calls:
            try:
                args = json.loads(call.function.arguments or "{}")
            except json.JSONDecodeError:
                logger.warning("参数不是合法 JSON: %s", call.function.arguments)
                args = {}
            result = run_tool(call.function.name, args)
            print(f"[工具] {call.function.name}({args}) -> {result}")
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": result,
                }
            )
    logger.warning("达到最大工具调用轮数 %s", MAX_STEPS)
    print("助手: 工具调用轮数过多，已停止")
    return None


def main():
    setup_logging()
    key = os.environ.get("DEEPSEEK_API_KEY")
    if not key:
        print("未设置 DEEPSEEK_API_KEY。请先在终端执行：")
        print('  export DEEPSEEK_API_KEY="你的key"')
        sys.exit(1)

    client = OpenAI(api_key=key, base_url="https://api.deepseek.com")
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    if len(sys.argv) > 1:
        ask(client, messages, " ".join(sys.argv[1:]))
        return

    print("输入 exit / quit / 退出 结束。")
    while True:
        user_text = input("你: ")
        if user_text.strip() in ("exit", "quit", "退出"):
            break
        if not user_text.strip():
            continue
        ask(client, messages, user_text)
    print("再见。")


if __name__ == "__main__":
    main()
