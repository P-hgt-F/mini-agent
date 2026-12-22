# Mini Agent

一个最小可复用的工具调用 Agent：调用 DeepSeek API，由 Python 程序负责执行工具并把结果回传给模型。

## 项目结构

```text
agent/
├── main.py          # Agent 主循环：交互模式 / 单次提问模式
├── tools.py         # 工具定义：TOOLS 字典 + tool_specs
├── requirements.txt
├── README.md
└── .gitignore
```

## 准备

```bash
source ~/.venvs/agent/bin/activate
export DEEPSEEK_API_KEY="你的key"
```

如果没有虚拟环境：

```bash
python3 -m venv ~/.venvs/agent
source ~/.venvs/agent/bin/activate
pip install -r requirements.txt
```

## 运行

单次提问：

```bash
cd ~/agent
python3 main.py 现在几点
python3 main.py 北京天气怎么样
```

交互模式：

```bash
python3 main.py
```

输入 `exit`、`quit` 或 `退出` 结束。

## 当前工具

| 工具 | 作用 | 参数 |
| --- | --- | --- |
| `get_time` | 获取当前时间 | 无 |
| `get_weather` | 查询城市当前天气（Open-Meteo，免 Key） | `city` |

## 添加新工具

1. 在 `tools.py` 里写一个返回字符串的函数；
2. 在 `TOOLS` 字典里登记：`"工具名": 函数名`；
3. 在 `tool_specs` 里加上函数声明（name、description、parameters）。

## 日志

`main.py` 用 Python `logging` 记录工具调用失败和模型调用失败。

```bash
LOG_LEVEL=DEBUG python3 main.py 现在几点
```

默认级别是 `INFO`。

## 注意

- 不要把 API Key 写进代码或提交到 Git；
- 工具内部出错时会被 `run_tool` 捕获并把错误信息回传给模型，Agent 循环不会直接崩掉。
