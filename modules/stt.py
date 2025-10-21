# -*- coding: utf-8 -*-
"""
stt.py — paraformer-zh 中文语音转写（优化版）
- FunASR + paraformer-zh
- 默认禁用代理&首选 HuggingFace，失败回退 ModelScope
- 新增: --fast (一键加速)、--srt、--json、--force-wav
- 批量/目录、VAD、标点、GPU、分块秒数 等同上一版

安装依赖:
    pip install funasr modelscope torch torchaudio -i https://pypi.tuna.tsinghua.edu.cn/simple
    # 可选：安装 ffmpeg（Windows 推荐从官网或 choco 安装），用于 --force-wav 预处理
示例:
    python stt.py "录音.m4a" --fast --srt
    python stt.py "D:\\audios" --recursive --cuda --srt --json
"""
import argparse
import os
import sys
import pathlib
import traceback
import tempfile
import subprocess
from typing import List, Tuple, Optional

# ========== 模型ID映射 ==========
MS_IDS = {
    "asr":  "iic/speech_paraformer-large_asr_nat-zh-cn-16k-common-vocab8404-pytorch",
    "vad":  "iic/speech_fsmn_vad_zh-cn-16k-common-pytorch",
    "punc": "iic/punc_ct-transformer_zh-cn-common-vocab272727-pytorch",
}
HF_IDS = {
    "asr":  "funaudio/paraformer-zh",
    "vad":  "funaudio/fsmn-vad",
    "punc": "funaudio/punc-ct-transformer-zh-cn",
}

AUDIO_EXTS = {".wav", ".mp3", ".m4a", ".flac", ".aac", ".wma", ".ogg", ".opus"}

def is_audio(p: pathlib.Path) -> bool:
    return p.suffix.lower() in AUDIO_EXTS

def discover_audio_paths(root: pathlib.Path, recursive: bool = False) -> List[pathlib.Path]:
    if root.is_file():
        return [root] if is_audio(root) else []
    if recursive:
        return [p for p in root.rglob("*") if p.is_file() and is_audio(p)]
    return [p for p in root.glob("*") if p.is_file() and is_audio(p)]

def out_txt_path(audio_path: pathlib.Path, out_dir: Optional[pathlib.Path]) -> pathlib.Path:
    if out_dir:
        out_dir.mkdir(parents=True, exist_ok=True)
        return out_dir / (audio_path.stem + ".txt")
    return audio_path.with_suffix(".txt")

def out_srt_path(audio_path: pathlib.Path, out_dir: Optional[pathlib.Path]) -> pathlib.Path:
    return (out_dir / (audio_path.stem + ".srt")) if out_dir else audio_path.with_suffix(".srt")

def out_json_path(audio_path: pathlib.Path, out_dir: Optional[pathlib.Path]) -> pathlib.Path:
    return (out_dir / (audio_path.stem + ".json")) if out_dir else audio_path.with_suffix(".json")

def disable_proxy_env():
    for k in ["HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"]:
        os.environ.pop(k, None)
    os.environ["NO_PROXY"] = "*"
    os.environ["no_proxy"] = "*"

def set_cpu_threads(n: int):
    # 提升 CPU 吞吐
    if n and n > 0:
        os.environ["OMP_NUM_THREADS"] = str(n)
        os.environ["MKL_NUM_THREADS"] = str(n)
        try:
            import torch
            torch.set_num_threads(n)
        except Exception:
            pass

def ffmpeg_available() -> bool:
    try:
        subprocess.run(["ffmpeg", "-version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
        return True
    except FileNotFoundError:
        return False

def force_to_wav_16k_mono(src: pathlib.Path) -> pathlib.Path:
    """用 ffmpeg 转成 16kHz、mono 的临时 WAV，返回临时路径"""
    if not ffmpeg_available():
        return src  # 无 ffmpeg 则直接返回原文件
    tmp_dir = pathlib.Path(tempfile.mkdtemp(prefix="stt_pre_"))
    dst = tmp_dir / (src.stem + "_16k_mono.wav")
    cmd = ["ffmpeg", "-y", "-i", str(src), "-ac", "1", "-ar", "16000", str(dst)]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
    return dst if dst.exists() else src

# =================== FunASR 相关 ===================
def _try_build_model(hub: str, use_cuda: bool, use_vad: bool, use_punc: bool, local_dir: Optional[str] = None):
    from funasr import AutoModel
    device = "cuda" if use_cuda else "cpu"
    kwargs = {
        "disable_update": True,
        "trust_remote_code": True,
        "device": device,
    }
    if hub == "local":
        if not local_dir or not os.path.isdir(local_dir):
            raise ValueError("hub=local 需要 --local-dir 且目录存在，包含 asr/vad/punc 子目录（按需可省）。")
        kwargs.update({
            "model":      os.path.join(local_dir, "asr"),
            "vad_model":  os.path.join(local_dir, "vad") if use_vad else None,
            "punc_model": os.path.join(local_dir, "punc") if use_punc else None,
            "hub": "local",
        })
    elif hub == "hf":
        kwargs.update({
            "model":      HF_IDS["asr"],
            "vad_model":  HF_IDS["vad"] if use_vad else None,
            "punc_model": HF_IDS["punc"] if use_punc else None,
            "hub": "hf",
        })
    else:  # "ms"
        kwargs.update({
            "model":      MS_IDS["asr"],
            "vad_model":  MS_IDS["vad"] if use_vad else None,
            "punc_model": MS_IDS["punc"] if use_punc else None,
            "hub": "ms",
        })
    return AutoModel(**kwargs)

def build_model_auto(preferred_hub: str, use_cuda: bool, use_vad: bool, use_punc: bool, local_dir: Optional[str]):
    if preferred_hub in {"ms", "hf", "local"}:
        return _try_build_model(preferred_hub, use_cuda, use_vad, use_punc, local_dir)

    last_err = None
    for hub in ("hf", "ms"):
        try:
            print(f"[INFO] 尝试加载模型（hub={hub}）...", file=sys.stderr)
            return _try_build_model(hub, use_cuda, use_vad, use_punc, local_dir=None)
        except Exception as e:
            last_err = e
            print(f"[WARN] hub={hub} 失败：{e}", file=sys.stderr)
    raise last_err

def transcribe_one(model, audio_path: pathlib.Path, batch_size_s: float = 300.0):
    """
    返回: (纯文本, 原始结果对象result)
    通常 result 形如: [{'text': '...', 'timestamp': [[s,e], ...]}]
    """
    results = model.generate(
        input=str(audio_path),
        batch_size_s=batch_size_s,
        use_itn=True,
    )
    text = ""
    try:
        if isinstance(results, list) and results and isinstance(results[0], dict):
            text = results[0].get("text", "")
        elif isinstance(results, dict):
            text = results.get("text", "")
    except Exception:
        pass
    if not text:
        text = str(results)
    return text, results

# =================== 字幕/时间戳 ===================
def sec_to_srt_time(sec: float) -> str:
    if sec < 0: sec = 0
    h = int(sec // 3600); m = int((sec % 3600) // 60); s = sec % 60
    return f"{h:02d}:{m:02d}:{int(s):02d},{int((s-int(s))*1000):03d}"

def write_srt(audio_path: pathlib.Path, out_dir: Optional[pathlib.Path], text: str, result):
    """
    粗粒度 SRT：若有 timestamp 列表，则用第一段起点到最后一段终点做一个整体条目；
    否则给一个 0->max(3, 文本秒估计) 的单条字幕。
    """
    srt_path = out_srt_path(audio_path, out_dir)
    start, end = 0.0, 0.0
    try:
        ts = None
        if isinstance(result, list) and result and isinstance(result[0], dict):
            ts = result[0].get("timestamp", None)
        elif isinstance(result, dict):
            ts = result.get("timestamp", None)
        if ts and isinstance(ts, list) and len(ts) >= 1 and len(ts[0]) >= 2:
            start = float(ts[0][0] or 0.0)
            last = ts[-1]
            end = float(last[1] if len(last) >= 2 else (start + 3.0))
        else:
            # 粗略估计时长：每个中文/词 ~0.33s，最低3s
            est = max(3.0, len(text) * 0.33)
            start, end = 0.0, est
    except Exception:
        end = max(3.0, len(text) * 0.33)

    with open(srt_path, "w", encoding="utf-8") as f:
        f.write("1\n")
        f.write(f"{sec_to_srt_time(start)} --> {sec_to_srt_time(end)}\n")
        f.write(text.strip() + "\n\n")
    return srt_path

def write_json(audio_path: pathlib.Path, out_dir: Optional[pathlib.Path], text: str, result):
    import json
    json_path = out_json_path(audio_path, out_dir)
    payload = {"text": text, "raw": result}
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    return json_path

# =================== 主逻辑 ===================
def main():
    parser = argparse.ArgumentParser(description="使用 paraformer-zh（FunASR）将音频转中文文本")
    parser.add_argument("input", help="音频文件或目录")
    parser.add_argument("--out", type=str, default=None, help="输出目录（默认与音频同目录）")
    parser.add_argument("--cuda", action="store_true", help="使用GPU（需CUDA版PyTorch）")
    parser.add_argument("--no-vad", action="store_true", help="关闭 VAD（默认开启）")
    parser.add_argument("--no-punc", action="store_true", help="关闭 标点恢复（默认开启）")
    parser.add_argument("--batch-size-s", type=float, default=300.0, help="长音频分块秒数")
    parser.add_argument("--recursive", action="store_true", help="目录递归")
    parser.add_argument("--hub", type=str, default="auto", choices=["auto", "ms", "hf", "local"],
                        help="模型来源：auto|ms|hf|local（默认auto：先hf再ms）")
    parser.add_argument("--local-dir", type=str, default=None, help="hub=local 时的本地模型根目录（含 asr/vad/punc 子目录）")
    parser.add_argument("--use-proxy", action="store_true", help="启用系统代理（默认禁用）")
    # 新增
    parser.add_argument("--fast", action="store_true", help="一键加速（等价于：--no-vad --no-punc --batch-size-s 600 --cpu-threads 8）")
    parser.add_argument("--srt", action="store_true", help="导出 SRT 字幕文件")
    parser.add_argument("--json", action="store_true", help="导出带时间戳的 JSON")
    parser.add_argument("--force-wav", action="store_true", help="预处理为 16kHz 单声道 WAV（需本机 ffmpeg）")
    parser.add_argument("--cpu-threads", type=int, default=0, help="CPU 线程数（仅CPU下有效；0表示默认）")
    args = parser.parse_args()

    # 默认禁用代理
    if not args.use_proxy:
        disable_proxy_env()

    # FAST 预设
    if args.fast:
        args.no_vad = True
        args.no_punc = True
        if args.batch_size_s < 600:
            args.batch_size_s = 600.0
        if args.cpu_threads == 0:
            args.cpu_threads = 8

    # CPU 多线程（无 CUDA 时有效）
    if not args.cuda and args.cpu_threads > 0:
        set_cpu_threads(args.cpu_threads)

    in_path = pathlib.Path(args.input)
    out_dir = pathlib.Path(args.out).resolve() if args.out else None
    if not in_path.exists():
        print(f"[ERR] 路径不存在：{in_path}", file=sys.stderr)
        sys.exit(1)

    audio_paths = discover_audio_paths(in_path, recursive=args.recursive)
    if not audio_paths:
        print(f"[ERR] 未发现音频文件；支持后缀：{', '.join(sorted(AUDIO_EXTS))}", file=sys.stderr)
        sys.exit(2)

    print(f"将处理 {len(audio_paths)} 个音频文件…", file=sys.stderr)

    use_vad = not args.no_vad
    use_punc = not args.no_punc

    # 构建模型
    try:
        model = build_model_auto(args.hub, args.cuda, use_vad, use_punc, args.local_dir)
    except Exception:
        print("[ERR] 模型加载失败：", file=sys.stderr)
        print("  - 如网络受限：已默认禁用代理；或改 --hub ms；或用 --hub local", file=sys.stderr)
        traceback.print_exc()
        sys.exit(3)

    ok, fail = 0, 0
    for ap in audio_paths:
        try:
            prep_path = force_to_wav_16k_mono(ap) if args.force_wav else ap
            text, raw = transcribe_one(model, prep_path, batch_size_s=args.batch_size_s)

            # 写文本
            outp = out_txt_path(ap, out_dir)
            outp.parent.mkdir(parents=True, exist_ok=True)
            outp.write_text((text or "").strip() + "\n", encoding="utf-8")

            # 可选：写 SRT / JSON
            if args.srt:
                srtp = write_srt(ap, out_dir, text, raw)
            if args.json:
                jsonp = write_json(ap, out_dir, text, raw)

            rel = os.path.relpath(ap, start=in_path if in_path.is_dir() else ap.parent)
            print(f"\n===== {rel} =====")
            print(text.strip())
            print(f"[已保存] {outp}")
            if args.srt:
                print(f"[已保存] {srtp}")
            if args.json:
                print(f"[已保存] {jsonp}")
            ok += 1
        except Exception as e:
            fail += 1
            print(f"[失败] {ap} -> {e}", file=sys.stderr)
            if ap.suffix.lower() == ".m4a":
                print("提示：可加 --force-wav 预转 16kHz mono WAV，常能解决可变码率/封装问题。", file=sys.stderr)

    print(f"\n完成：成功 {ok} 个，失败 {fail} 个。", file=sys.stderr)

if __name__ == "__main__":
    main()
