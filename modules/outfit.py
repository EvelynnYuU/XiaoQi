from modules import tts, llm

def suggest_outfit(weather_info):
    prompt = f"现在的天气是：{weather_info}，请给出穿搭建议"
    reply = llm.call_hunyuan_llm([{"role":"user","content":prompt}])
    tts.speak(reply)
    return reply
