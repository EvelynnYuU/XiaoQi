# 简单的中文系统兼容性测试
# 测试PowerShell命令在中文系统中的执行

import subprocess
import csv
import io
import os

def test_powershell_chinese_output():
    """测试PowerShell在中文系统中的输出"""
    print("=" * 50)
    print("PowerShell 中文输出测试")
    print("=" * 50)
    
    try:
        # 设置环境变量以支持中文输出
        env = os.environ.copy()
        env['PYTHONIOENCODING'] = 'utf-8'
        
        # 测试Get-StartApps命令
        print("测试1: Get-StartApps 命令")
        print("-" * 30)
        
        command = 'Get-StartApps | ConvertTo-Csv -NoTypeInformation'
        result = subprocess.run(
            ['powershell', '-NoProfile', '-Command', command],
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace',
            timeout=25,
            env=env
        )
        
        if result.returncode == 0:
            print("[成功] PowerShell命令执行成功")
            print(f"输出长度: {len(result.stdout)} 字符")
            
            # 解析CSV输出
            reader = csv.DictReader(io.StringIO(result.stdout))
            fieldnames = reader.fieldnames
            
            print(f"列名: {fieldnames}")
            
            # 检测列名
            name_field = None
            id_field = None
            
            for field in fieldnames:
                if field and field.lower() in ['name', '名称', '应用名称']:
                    name_field = field
                elif field and field.lower() in ['appid', '应用id', 'app_id', '应用标识符']:
                    id_field = field
            
            print(f"检测到的名称列: {name_field}")
            print(f"检测到的ID列: {id_field}")
            
            # 显示前几个应用
            apps = []
            for row in reader:
                if name_field and id_field:
                    apps.append((row.get(name_field), row.get(id_field)))
                if len(apps) >= 5:
                    break
            
            print("前5个应用:")
            for i, (name, app_id) in enumerate(apps):
                # 安全地处理可能包含特殊字符的应用名称
                safe_name = name.encode('gbk', errors='replace').decode('gbk') if name else "未知"
                safe_app_id = app_id.encode('gbk', errors='replace').decode('gbk') if app_id else "未知"
                print(f"  {i+1}. {safe_name} -> {safe_app_id}")
                
        else:
            print(f"[失败] PowerShell命令执行失败")
            print(f"错误输出: {result.stderr}")
        
        print()
        
        # 测试系统语言检测
        print("测试2: 系统语言检测")
        print("-" * 30)
        
        culture_command = "Get-Culture | Select-Object Name,DisplayName | ConvertTo-Csv -NoTypeInformation"
        result = subprocess.run(
            ['powershell', '-NoProfile', '-Command', culture_command],
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace',
            timeout=10,
            env=env
        )
        
        if result.returncode == 0:
            print("[成功] 系统语言检测成功")
            # 安全地处理输出
            safe_output = result.stdout.strip().encode('gbk', errors='replace').decode('gbk')
            print(f"输出: {safe_output}")
            
            # 检测是否为中文系统
            output = result.stdout.lower()
            chinese_indicators = ['中文', 'chinese', 'zh-cn', 'zh-tw', 'zh-hk']
            is_chinese = any(indicator in output for indicator in chinese_indicators)
            print(f"是否为中文系统: {is_chinese}")
        else:
            print(f"[失败] 系统语言检测失败: {result.stderr}")
        
        print()
        print("=" * 50)
        print("测试完成！")
        print("=" * 50)
        
    except Exception as e:
        print(f"[错误] 测试过程中发生错误: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_powershell_chinese_output()
