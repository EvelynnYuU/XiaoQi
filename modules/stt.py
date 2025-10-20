# 使用FunASR的Paraformer模型替代阿里云旧版API
from funasr import AutoModel
import os

# 初始化Paraformer模型（第一次运行会自动下载）
model = AutoModel(model="paraformer-zh", model_revision="v2.0.4")

def listen(filepath="C:/Users/asus/Desktop/go-test/VocalPet-Vivi/modules/录音.m4a"):
    """
    使用Paraformer本地模型进行语音识别
    """
    # 检查文件是否存在
    if not os.path.exists(filepath):
        print("❌ 音频文件不存在:", filepath)
        return ""
    
    # 调用Paraformer进行识别
    try:
        result = model.generate(input=filepath)
        text = result[0]["text"]
        print("🗣 识别结果:", text)
        return text
    except Exception as e:
        print("❌ 识别失败:", str(e))
        return ""

def test_listen_function():
    """
    测试语音识别功能
    """
    print("🐱 开始测试语音识别功能...")
    print("=" * 50)
    
    # 测试文件路径
    test_file = "C:/Users/asus/Desktop/go-test/VocalPet-Vivi/modules/录音.m4a"
    
    # 检查文件是否存在
    if not os.path.exists(test_file):
        print(f"❌ 测试文件不存在: {test_file}")
        print("💡 请确保录音文件路径正确")
        return False
    
    print(f"✅ 找到测试文件: {test_file}")
    print("🔊 开始语音识别...")
    
    # 调用识别函数
    try:
        result = listen(test_file)
        
        if result:
            print("🎉 测试成功！")
            print(f"📝 识别内容: {result}")
            return True
        else:
            print("😿 识别结果为空")
            return False
            
    except Exception as e:
        print(f"💥 测试过程中出现异常: {e}")
        return False

def batch_test():
    """
    批量测试多个音频文件
    """
    test_files = [
        "C:/Users/asus/Desktop/go-test/VocalPet-Vivi/modules/录音.m4a",
        # 可以添加更多测试文件路径
        # "C:/path/to/another/audio.wav",
    ]
    
    print("🐱 开始批量测试...")
    print("=" * 50)
    
    success_count = 0
    for i, file_path in enumerate(test_files, 1):
        print(f"\n📁 测试文件 {i}/{len(test_files)}: {os.path.basename(file_path)}")
        
        if os.path.exists(file_path):
            result = listen(file_path)
            if result:
                success_count += 1
                print(f"✅ 第{i}个文件识别成功")
            else:
                print(f"❌ 第{i}个文件识别失败")
        else:
            print(f"⚠️  第{i}个文件不存在，跳过")
    
    print("=" * 50)
    print(f"📊 测试完成: {success_count}/{len(test_files)} 个文件识别成功")
    
    return success_count == len(test_files)

if __name__ == "__main__":
    print("🎯 语音识别测试程序")
    print("选择测试模式:")
    print("1. 单文件测试")
    print("2. 批量测试")
    
    choice = input("请输入选择 (1 或 2): ").strip()
    
    if choice == "1":
        test_listen_function()
    elif choice == "2":
        batch_test()
    else:
        print("❌ 无效选择，退出程序")