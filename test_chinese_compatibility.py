# 中文系统兼容性测试脚本
# 用于测试Windows-MCP在中文Windows系统中的兼容性

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.desktop.service import Desktop

def test_chinese_compatibility():
    """测试中文系统兼容性"""
    print("=" * 50)
    print("Windows-MCP 中文系统兼容性测试")
    print("=" * 50)
    
    try:
        # 初始化桌面服务
        desktop = Desktop()
        
        print(f"系统语言: {desktop.system_language}")
        print(f"是否为中文系统: {desktop.is_chinese_system}")
        print(f"系统编码: {desktop.encoding}")
        print()
        
        # 测试获取开始菜单应用
        print("测试1: 获取开始菜单应用列表")
        print("-" * 30)
        apps_map = desktop.get_apps_from_start_menu()
        
        if apps_map:
            print(f"成功获取到 {len(apps_map)} 个应用")
            print("前5个应用:")
            for i, (name, app_id) in enumerate(list(apps_map.items())[:5]):
                print(f"  {i+1}. {name} -> {app_id}")
        else:
            print("❌ 无法获取应用列表")
        print()
        
        # 测试PowerShell命令执行
        print("测试2: PowerShell命令执行")
        print("-" * 30)
        test_command = "Get-Culture | Select-Object Name,DisplayName"
        response, status = desktop.execute_command(test_command)
        
        if status == 0:
            print("✅ PowerShell命令执行成功")
            print(f"输出: {response.strip()}")
        else:
            print(f"❌ PowerShell命令执行失败: {response}")
        print()
        
        # 测试应用启动（如果找到记事本）
        print("测试3: 应用启动测试")
        print("-" * 30)
        test_apps = ['notepad', '记事本', 'calculator', '计算器']
        
        for app_name in test_apps:
            if app_name.lower() in apps_map:
                print(f"尝试启动: {app_name}")
                response, status = desktop.launch_app(app_name)
                if status == 0:
                    print(f"✅ {app_name} 启动成功")
                else:
                    print(f"❌ {app_name} 启动失败: {response}")
                break
        else:
            print("未找到可测试的应用")
        print()
        
        # 测试系统信息获取
        print("测试4: 系统信息获取")
        print("-" * 30)
        windows_version = desktop.get_windows_version()
        user_account_type = desktop.get_user_account_type()
        dpi_scaling = desktop.get_dpi_scaling()
        screen_size = desktop.get_screen_size()
        
        print(f"Windows版本: {windows_version}")
        print(f"用户账户类型: {user_account_type}")
        print(f"DPI缩放: {dpi_scaling}")
        print(f"屏幕尺寸: {screen_size.width}x{screen_size.height}")
        print()
        
        print("=" * 50)
        print("测试完成！")
        print("=" * 50)
        
    except Exception as e:
        print(f"❌ 测试过程中发生错误: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_chinese_compatibility()
