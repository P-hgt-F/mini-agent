"""模型可以调用的工具。每个工具是一个函数，返回字符串。"""

import datetime
import json
import urllib.parse
import urllib.request

WEATHER_CODES = {
    0: "晴",
    1: "晴间多云",
    2: "多云",
    3: "阴",
    45: "雾",
    48: "雾凇",
    51: "小毛毛雨",
    53: "毛毛雨",
    55: "大毛毛雨",
    61: "小雨",
    63: "中雨",
    65: "大雨",
    71: "小雪",
    73: "中雪",
    75: "大雪",
    80: "阵雨",
    81: "强阵雨",
    82: "暴阵雨",
    95: "雷暴",
}


def get_time():
    """返回当前时间。"""
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def get_weather(city):
    """查询城市当前天气，使用 Open-Meteo（免 API Key）。"""
    city = (city or "").strip()
    if not city:
        raise ValueError("city 不能为空")

    geo_url = "https://geocoding-api.open-meteo.com/v1/search?" + urllib.parse.urlencode(
        {"name": city, "count": 1, "language": "zh", "format": "json"}
    )
    with urllib.request.urlopen(geo_url, timeout=10) as resp:
        geo = json.loads(resp.read().decode("utf-8"))

    results = geo.get("results") or []
    if not results:
        return f"没有找到城市：{city}"

    place = results[0]
    forecast_url = "https://api.open-meteo.com/v1/forecast?" + urllib.parse.urlencode(
        {
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "current": "temperature_2m,wind_speed_10m,weather_code",
        }
    )
    with urllib.request.urlopen(forecast_url, timeout=10) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    current = data.get("current", {})
    code = current.get("weather_code")
    desc = WEATHER_CODES.get(code, f"天气代码 {code}")
    return (
        f"{place.get('name', city)}：{desc}，"
        f"气温 {current.get('temperature_2m')}°C，"
        f"风速 {current.get('wind_speed_10m')} km/h"
    )


TOOLS = {
    "get_time": get_time,
    "get_weather": get_weather,
}

tool_specs = [
    {
        "type": "function",
        "function": {
            "name": "get_time",
            "description": "获取当前时间",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "查询某城市当前天气",
            "parameters": {
                "type": "object",
                "properties": {"city": {"type": "string"}},
                "required": ["city"],
            },
        },
    },
]
