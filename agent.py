import os, json, datetime
from openai import OpenAI

client = OpenAI(api_key=os.environ["DEEPSEEK_API_KEY"],
                base_url="https://api.deepseek.com")

def get_time():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

tools = [{
    "type": "function",
    "function": {
        "name": "get_time",
        "description": "获取当前时间",
        "parameters": {"type": "object", "properties": {}}
    }
}]

messages = [{"role": "user", "content": "现在几点了？请帮我查一下。"}]

while True:
    resp = client.chat.completions.create(
        model="deepseek-chat", messages=messages, tools=tools)
    msg = resp.choices[0].message
    messages.append(msg)
    if not msg.tool_calls:
        print("模型回答:", msg.content)
        break
    for tc in msg.tool_calls:
        name = tc.function.name
        args = json.loads(tc.function.arguments or "{}")
        result = get_time() if name == "get_time" else f"未知工具: {name}"
        print(f"[调用工具] {name}({args}) -> {result}")
        messages.append({"role": "tool",
                         "tool_call_id": tc.id,
                         "content": result})
