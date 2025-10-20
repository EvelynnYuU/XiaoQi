import requests

HUNYUAN_API_KEY = "你的KEY"
HUNYUAN_URL = "https://api.hunyuan.cloud.tencent.com/v1/chat/completions"

def call_hunyuan_llm(messages, session_id="default"):
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {HUNYUAN_API_KEY}"
    }
    payload = {
        "model": "hunyuan-turbos-latest",
        "messages": messages,
        "enable_enhancement": True
    }
    try:
        resp = requests.post(HUNYUAN_URL, headers=headers, json=payload, timeout=15)
        resp.raise_for_status()
        result = resp.json()
        return result['choices'][0]['message']['content']
    except Exception as e:
        print("LLM调用失败:", e)
        return "抱歉，我暂时无法回答。"
