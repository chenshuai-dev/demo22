import requests
import os
from dotenv import load_dotenv

load_dotenv()  # 加载 .env 文件中的环境变量

def get_weather(city: str) -> str:
    """根据城市名查询实时天气（支持常见中文城市）"""
    API_KEY = os.environ.get('OPENWEATHER_API_KEY')
    if not API_KEY:
        return "请先在 .env 文件中配置 OPENWEATHER_API_KEY"

    # 中文城市名转英文的映射（可随时扩展）
    city_map = {
        "武汉": "Wuhan",
        "北京": "Beijing",
        "上海": "Shanghai",
        "广州": "Guangzhou",
        "深圳": "Shenzhen",
        "杭州": "Hangzhou",
        "南京": "Nanjing",
        "成都": "Chengdu",
        "重庆": "Chongqing",
        "西安": "Xi'an",
        "香港": "Hong Kong",
        "澳门": "Macau",
        "台北": "Taipei",
        "襄阳": "Xiangyang"
    }
    # 如果输入的中文城市在映射表中，用英文名；否则保留原输入（可能是英文或其它）
    city_en = city_map.get(city, city)

    url = f"http://api.openweathermap.org/data/2.5/weather?q={city_en}&appid={API_KEY}&units=metric&lang=zh_cn"
    try:
        r = requests.get(url, timeout=5)
        data = r.json()
        if r.status_code == 200:
            temp = data['main']['temp']
            desc = data['weather'][0]['description']
            return f"{city} 天气：{desc}，{temp}°C"
        # 如果英文名失败，尝试原输入（可能是英文城市名）
        return f"查询失败：{data.get('message', '未知错误')}"
    except Exception as e:
        return f"请求出错：{str(e)}"

if __name__ == "__main__":
    city = input("请输入城市名：")
    print(get_weather(city))