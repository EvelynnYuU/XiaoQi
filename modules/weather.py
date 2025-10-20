import requests

WEATHER_API_KEY = "1e37b4bfd425bf9e5130fe80329a60e6"

def get_weather_smart(city_name=None):
    """
    智能天气查询（推荐使用这个）
    :param city_name: None=当前城市, 字符串=指定城市
    """
    try:
        # 确定要查询的城市
        if city_name is None:
            ip_info = requests.get("https://ipinfo.io/json").json()
            city = ip_info.get("city")
            query_city = city
        else:
            query_city = city_name
        
        # 统一查询逻辑
        weather = requests.get(
            f"http://api.openweathermap.org/data/2.5/weather?q={query_city}&appid={WEATHER_API_KEY}&units=metric"
        ).json()
        
        desc = weather['weather'][0]['description']
        temp = weather['main']['temp']
        print(f"{query_city}的天气: {desc}, 温度{temp}°C")
        return f"{query_city}的天气: {desc}, 温度{temp}°C"
        
    except Exception as e:
        print(f"获取天气失败: {e}")
        return "无法获取天气信息"

# 测试代码
if __name__ == "__main__":
    get_weather_smart()          # 当前城市
    get_weather_smart("Shanghai") # 指定城市