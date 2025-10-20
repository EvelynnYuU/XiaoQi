import subprocess
from everything import Everything
from modules import tts

def play_music(song_name):
    e = Everything()
    results = e.search(song_name + ".mp3")
    if results:
        song_path = results[0].path
        subprocess.Popen(["start", song_path], shell=True)
        tts.speak(f"正在播放 {song_name}")
    else:
        tts.speak(f"未找到 {song_name}")
