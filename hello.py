import os
from openai import OpenAI

key = os.environ.get("DEEPSEEK_API_KEY")
if not key:
    raise SystemExit("没找到 DEEPSEEK_API_KEY，回去检查上一条命令")

client = OpenAI(api_key=key, base_url="https://api.deepseek.com")
resp = client.chat.completions.create(
    model="deepseek-chat",
    messages=[{"role": "user", "content": "用一句话自我介绍"}],
)
print(resp.choices[0].message.content)
