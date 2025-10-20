import torch
import sys
from scipy.io import wavfile

# ---------- 配置本地路径 ----------
LOCAL_MODEL_DIR = r"C:\Users\asus\Desktop\go-test\VocalPet-Vivi\models\Bert-VITS2"
MODEL_PATH = r"C:\Users\asus\Desktop\go-test\VocalPet-Vivi\models\MoeGoe-Simple-API-main\models\G_114000.pth"
CONFIG_PATH = r"C:\Users\asus\Desktop\go-test\VocalPet-Vivi\models\MoeGoe-Simple-API-main\models\config (1).json"

sys.path.append(LOCAL_MODEL_DIR)

# ---------- 本地导入 ----------
from models import SynthesizerTrn
import utils
from text.symbols import symbols
import commons

# ---------- 离线 TTS 函数 ----------
def offline_tts(text, output_path="output.wav", speaker_id=0):
    # 加载配置
    hps = utils.get_hparams_from_file(CONFIG_PATH)
    
    # 初始化模型
    net_g = SynthesizerTrn(
        len(symbols),
        hps.data.filter_length // 2 + 1,
        hps.train.segment_size // hps.data.hop_length,
        n_speakers=hps.data.n_speakers,
        **hps.model
    )
    net_g.eval()
    utils.load_checkpoint(MODEL_PATH, net_g, None)
    
    # ---------- 文本处理（完全离线） ----------
    # 直接用符号表映射字符，避免 clean_text 调用 transformers
    seq = [symbols.index(c) for c in text if c in symbols]
    
    # 如果配置中 add_blank，插入0
    if hps.data.add_blank:
        seq = commons.intersperse(seq, 0)
    
    stn_tst = torch.LongTensor(seq)
    
    # ---------- 推理生成音频 ----------
    with torch.no_grad():
        x_tst = stn_tst.unsqueeze(0)
        x_tst_lengths = torch.LongTensor([stn_tst.size(0)])
        sid = torch.LongTensor([speaker_id])
        
        audio = net_g.infer(
            x_tst, x_tst_lengths, sid=sid,
            noise_scale=0.667, noise_scale_w=0.8, length_scale=1.0
        )[0][0, 0].cpu().numpy()
    
    # ---------- 保存音频 ----------
    wavfile.write(output_path, hps.data.sampling_rate, audio)
    print(f"生成完成: {output_path}")


# ---------- 测试 ----------
if __name__ == "__main__":
    offline_tts(
        text="你好呀，我是薇薇安！",
        output_path="hello.wav",
        speaker_id=18
    )
