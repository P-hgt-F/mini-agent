import os, json, datetime
from openai import OpenAI

client = OpenAI(api_key=os.environ["DEEPSEEK_API_KEY"],
                base_url="https://api.deepseek.com")

def get_time():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

TOOLS = {"get_time": get_time}

tool_specs = [
    {"type": "function", "function": {
        "name": "get_time", "description": "获取当前时间",
        "parameters": {"type": "object", "properties": {}}}},
    {"type": "function", "function": {
        "name": "get_weather", "description": "查询某城市天气",
        "parameters": {"type": "object",
                       "properties": {"city": {"type": "string"}},
                       "required": ["city"]}}},
]

def run_tool(name, args):
    fn = TOOLS.get(name)
    if fn is None:
        return f"错误：没有名为 {name} 的工具"
    try:
        return str(fn(**args))
    except Exception as e:
        return f"错误：工具 {name} 执行失败: {e}"

messages = [{"role": "system", "content": "你是一个会使用工具的助手。"}]

while True:
    user = input("你: ")
    if user in ("exit", "quit", "退出"):
        break
    messages.append({"role": "user", "content": user})
    while True:
        resp = client.chat.completions.create(
            model="deepseek-chat", messages=messages, tools=tool_specs)
        msg = resp.choices[0].message
        messages.append(msg)
        if not msg.tool_calls:
            print("助手:", msg.content)
            break
        for tc in msg.tool_calls:
            try:
                args = json.loads(tc.function.arguments or "{}")
            except Exception:
                args = {}
            result = run_tool(tc.function.name, args)
            print(f"[工具] {tc.function.name}({args}) -> {result}")
            messages.append({"role": "tool",
                             "tool_call_id": tc.id,
                             "content": result})
