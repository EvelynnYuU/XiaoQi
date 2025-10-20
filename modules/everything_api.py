import subprocess
from everything import Everything
from modules import tts

def open_app(app_name):
    e = Everything()
    results = e.search(app_name)
    if results:
        app_path = results[0].path
        subprocess.Popen([app_path])
        tts.speak(f"已打开 {app_name}")
    else:
        tts.speak(f"未找到 {app_name}")
