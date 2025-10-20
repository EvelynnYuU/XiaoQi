# Windows桌面服务模块
# 提供桌面状态管理、应用程序控制和系统交互功能

from uiautomation import Control, GetRootControl, IsIconic, IsZoomed, IsWindowVisible, ControlType, ControlFromCursor, IsTopLevelWindow, ShowWindow, ControlFromHandle, GetForegroundWindow, SetForegroundWindow, GetScreenSize  # UI自动化库
from src.desktop.config import EXCLUDED_APPS, AVOIDED_APPS, BROWSER_NAMES, PROCESS_PER_MONITOR_DPI_AWARE  # 桌面配置
from src.desktop.views import DesktopState, App, Size, Status  # 桌面数据模型
from PIL.Image import Image as PILImage  # PIL图像处理
from locale import getpreferredencoding  # 获取系统编码
from contextlib import contextmanager  # 上下文管理器
from src.tree.service import Tree  # UI树服务
from fuzzywuzzy import process as fuzzy_process  # 模糊字符串匹配
from typing import Optional  # 类型提示
from psutil import Process  # 进程管理
from time import sleep  # 时间延迟
from io import BytesIO  # 字节流处理
from PIL import Image  # 图像处理
import win32process  # Windows进程API
import subprocess  # 子进程管理
import pyautogui  # GUI自动化
import win32con  # Windows常量
import ctypes  # C类型库
import csv  # CSV文件处理
import os  # 操作系统接口
import io  # 输入输出流
import sys  # 系统接口

def safe_print(text: str):
    """安全打印函数，处理编码问题"""
    try:
        print(text)
    except UnicodeEncodeError:
        # 如果UTF-8编码失败，尝试使用GBK编码
        try:
            print(text.encode('gbk', errors='replace').decode('gbk'))
        except:
            # 如果都失败，使用ASCII替换
            print(text.encode('ascii', errors='replace').decode('ascii'))

class Desktop:
    """桌面服务类 - 管理Windows桌面状态和应用程序控制"""
    
    def __init__(self):
        """初始化桌面服务"""
        # 设置控制台编码为UTF-8（Windows系统）
        if sys.platform == "win32":
            os.system("chcp 65001 >nul 2>&1")
            os.environ['PYTHONIOENCODING'] = 'utf-8'
            if hasattr(sys.stdout, 'reconfigure'):
                sys.stdout.reconfigure(encoding='utf-8')
            if hasattr(sys.stderr, 'reconfigure'):
                sys.stderr.reconfigure(encoding='utf-8')
        
        ctypes.windll.shcore.SetProcessDpiAwareness(PROCESS_PER_MONITOR_DPI_AWARE)  # 设置DPI感知
        self.encoding=getpreferredencoding()  # 获取系统编码
        self.desktop_state=None  # 桌面状态缓存
        
        # 检测系统语言并显示信息
        self.system_language = self.get_default_language()  # 获取系统语言
        self.is_chinese_system = self._is_chinese_system()  # 检测是否为中文系统
        
        if self.is_chinese_system:
            safe_print(f"检测到中文Windows系统 ({self.system_language})，已启用中文兼容模式")
        else:
            safe_print(f"检测到系统语言: {self.system_language}")
    
    def _is_chinese_system(self) -> bool:
        """检测是否为中文系统"""
        chinese_indicators = ['中文', 'Chinese', 'zh-CN', 'zh-TW', 'zh-HK']
        return any(indicator in self.system_language for indicator in chinese_indicators)
        
    def get_state(self,use_vision:bool=False)->DesktopState:
        """获取桌面状态"""
        tree=Tree(self)  # 创建UI树服务
        active_app,apps=self.get_apps()  # 获取应用程序列表
        tree_state=tree.get_state()  # 获取UI树状态
        if use_vision:  # 如果需要视觉截图
            annotated_screenshot=tree.annotated_screenshot(tree_state.interactive_nodes,scale=0.5)  # 生成标注截图
            screenshot=self.screenshot_in_bytes(annotated_screenshot)  # 转换为字节
        else:
            screenshot=None
        self.desktop_state=DesktopState(apps= apps,active_app=active_app,screenshot=screenshot,tree_state=tree_state)  # 创建桌面状态
        return self.desktop_state
    
    def get_window_element_from_element(self,element:Control)->Control|None:
        """从元素获取窗口元素"""
        while element is not None:  # 向上遍历父元素
            if IsTopLevelWindow(element.NativeWindowHandle):  # 检查是否为顶级窗口
                return element
            element = element.GetParentControl()  # 获取父控件
        return None
    
    def get_active_app(self,apps:list[App])->App|None:
        """获取当前活动应用程序"""
        try:
            handle=GetForegroundWindow()  # 获取前台窗口句柄
            for app in apps:  # 遍历应用程序列表
                if app.handle!=handle:  # 检查句柄是否匹配
                    continue
                return app
        except Exception as ex:
            print(f"错误: {ex}")
        return None
    
    def get_app_status(self,control:Control)->Status:
        """获取应用程序状态"""
        if IsIconic(control.NativeWindowHandle):  # 检查是否最小化
            return Status.MINIMIZED
        elif IsZoomed(control.NativeWindowHandle):  # 检查是否最大化
            return Status.MAXIMIZED
        elif IsWindowVisible(control.NativeWindowHandle):  # 检查是否可见
            return Status.NORMAL
        else:
            return Status.HIDDEN  # 隐藏状态
    
    def get_cursor_location(self)->tuple[int,int]:
        """获取光标位置"""
        position=pyautogui.position()  # 获取鼠标位置
        return (position.x,position.y)
    
    def get_element_under_cursor(self)->Control:
        """获取光标下的元素"""
        return ControlFromCursor()  # 获取光标下的控件
    
    def get_apps_from_start_menu(self)->dict[str,str]:
        """从开始菜单获取应用程序列表 - 支持中文系统"""
        command='Get-StartApps | ConvertTo-Csv -NoTypeInformation'  # PowerShell命令
        apps_info,_=self.execute_command(command)  # 执行命令
        
        if not apps_info:  # 如果没有输出
            return {}
            
        reader=csv.DictReader(io.StringIO(apps_info))  # 创建CSV读取器
        
        # 检测列名（支持中英文）
        fieldnames = reader.fieldnames
        name_field = None
        id_field = None
        
        # 查找名称列
        for field in fieldnames:
            if field and field.lower() in ['name', '名称', '应用名称']:
                name_field = field
                break
        
        # 查找ID列
        for field in fieldnames:
            if field and field.lower() in ['appid', '应用id', 'app_id', '应用标识符']:
                id_field = field
                break
        
        # 如果找不到标准列名，使用第一个和第二个字段
        if not name_field or not id_field:
            if len(fieldnames) >= 2:
                name_field = fieldnames[0]
                id_field = fieldnames[1]
            else:
                return {}
        
        # 构建应用映射
        apps_map = {}
        for row in reader:
            app_name = row.get(name_field)
            app_id = row.get(id_field)
            if app_name and app_id:
                apps_map[app_name.lower()] = app_id
        
        return apps_map
    
    def execute_command(self,command:str)->tuple[str,int]:
        """执行PowerShell命令 - 支持中文输出"""
        try:
            # 设置环境变量以支持中文输出
            env = os.environ.copy()
            env['PYTHONIOENCODING'] = 'utf-8'
            
            result = subprocess.run(
                ['powershell', '-NoProfile', '-Command', command],  # 执行PowerShell命令
                capture_output=True,  # 捕获输出
                text=True,  # 以文本模式处理输出
                encoding='utf-8',  # 使用UTF-8编码
                errors='replace',  # 替换无法解码的字符
                timeout=25,  # 超时时间
                cwd=os.path.expanduser(path='~'),  # 工作目录
                env=env  # 使用修改后的环境变量
            )
            stdout=result.stdout  # 标准输出
            stderr=result.stderr  # 标准错误
            return (stdout or stderr,result.returncode)  # 返回输出和状态码
        except subprocess.TimeoutExpired:  # 超时异常
            return ('命令执行超时', 1)
        except Exception as e:  # 其他异常
            return (f'命令执行失败: {str(e)}', 1)
        
    def is_app_browser(self,node:Control):
        """检查应用程序是否为浏览器"""
        process=Process(node.ProcessId)  # 获取进程信息
        return process.name() in BROWSER_NAMES  # 检查进程名是否在浏览器列表中
    
    def get_default_language(self)->str:
        """获取系统默认语言"""
        command="Get-Culture | Select-Object Name,DisplayName | ConvertTo-Csv -NoTypeInformation"  # PowerShell命令
        response,_=self.execute_command(command)  # 执行命令
        reader=csv.DictReader(io.StringIO(response))  # 创建CSV读取器
        result = "".join([row.get('DisplayName') for row in reader])  # 返回显示名称
        
        # 处理编码问题，确保返回的字符串可以安全打印
        try:
            # 尝试编码为GBK，如果失败则使用ASCII
            result.encode('gbk')
            return result
        except UnicodeEncodeError:
            # 如果包含无法编码的字符，返回Name字段
            command="Get-Culture | Select-Object Name | ConvertTo-Csv -NoTypeInformation"
            response,_=self.execute_command(command)
            reader=csv.DictReader(io.StringIO(response))
            return "".join([row.get('Name') for row in reader])
    
    def resize_app(self,size:tuple[int,int]=None,loc:tuple[int,int]=None)->tuple[str,int]:
        """调整应用程序窗口大小或位置"""
        self.get_state()  # 获取当前状态
        active_app=self.desktop_state.active_app  # 获取活动应用
        if active_app is None:  # 如果没有活动应用
            return "未找到活动应用",1
        if active_app.status==Status.MINIMIZED:  # 如果应用已最小化
            return f"{active_app.name} 已最小化",1
        elif active_app.status==Status.MAXIMIZED:  # 如果应用已最大化
            return f"{active_app.name} 已最大化",1
        else:
            app_control=ControlFromHandle(active_app.handle)  # 获取应用控件
            if loc is None:  # 如果没有指定位置
                x=app_control.BoundingRectangle.left  # 获取当前X坐标
                y=app_control.BoundingRectangle.top  # 获取当前Y坐标
                loc=(x,y)
            if size is None:  # 如果没有指定大小
                width=app_control.BoundingRectangle.width()  # 获取当前宽度
                height=app_control.BoundingRectangle.height()  # 获取当前高度
                size=(width,height)
            x,y=loc  # 解包位置
            width,height=size  # 解包大小
            app_control.MoveWindow(x,y,width,height)  # 移动窗口
            return (f'{active_app.name} 已调整为 {width}x{height}，位置 {x},{y}。',0)
    
    def is_app_running(self, name: str) -> bool:
        """检查应用程序是否正在运行"""
        if self.desktop_state is None:  # 如果状态为空
            self.get_state()  # 获取状态
        apps = {app.name: app for app in [self.desktop_state.active_app] + self.desktop_state.apps if app is not None}  # 创建应用字典
        return fuzzy_process.extractOne(name, list(apps.keys()), score_cutoff=60) is not None  # 模糊匹配应用名

    def launch_app(self,name:str)->tuple[str,int]:
        """启动应用程序 - 支持中文系统"""
        apps_map=self.get_apps_from_start_menu()  # 获取开始菜单应用
        
        if not apps_map:  # 如果无法获取应用列表
            if self.is_chinese_system:
                return (f'无法获取开始菜单应用列表，请检查PowerShell是否正常工作', 1)
            else:
                return (f'Failed to get start menu apps list', 1)
        
        # 改进的匹配逻辑：支持中英文混合匹配
        matched_app = None
        
        # 中英文应用名称映射
        app_name_mapping = {
            'notepad': '记事本',
            'calculator': '计算器',
            'paint': '画图',
            'wordpad': '写字板',
            'explorer': '文件资源管理器',
            'cmd': '命令提示符',
            'powershell': 'Windows PowerShell',
            'taskmgr': '任务管理器',
            'msconfig': '系统配置',
            'regedit': '注册表编辑器',
            'control': '控制面板',
            'devmgmt': '设备管理器',
            'services': '服务',
            'eventvwr': '事件查看器',
            'perfmon': '性能监视器'
        }
        
        # 首先尝试映射匹配
        mapped_name = app_name_mapping.get(name.lower())
        if mapped_name:
            for app_name in apps_map.keys():
                if mapped_name.lower() in app_name.lower():
                    matched_app = (app_name, 95)
                    break
        
        # 如果没有映射匹配，尝试精确匹配（不区分大小写）
        if matched_app is None:
            for app_name in apps_map.keys():
                if app_name.lower() == name.lower():
                    matched_app = (app_name, 100)
                    break
        
        # 如果没有精确匹配，尝试模糊匹配
        if matched_app is None:
            matched_app = fuzzy_process.extractOne(name, apps_map.keys(), score_cutoff=60)
        
        # 如果还是没有匹配，尝试部分匹配
        if matched_app is None:
            for app_name in apps_map.keys():
                if name.lower() in app_name.lower() or app_name.lower() in name.lower():
                    matched_app = (app_name, 80)
                    break
        
        if matched_app is None:  # 如果没有匹配
            # 提供更详细的错误信息
            available_apps = list(apps_map.keys())[:5]  # 显示前5个可用应用
            if self.is_chinese_system:
                return (f'{name.title()} 在开始菜单中未找到。\n可用应用示例: {", ".join(available_apps)}', 1)
            else:
                return (f'{name.title()} not found in start menu. Available apps: {", ".join(available_apps)}', 1)
        
        app_name,_=matched_app  # 解包匹配结果
        appid=apps_map.get(app_name)  # 获取应用ID
        if appid is None:  # 如果没有应用ID
            if self.is_chinese_system:
                return (f'{name.title()} 的应用ID未找到', 1)
            else:
                return (f'App ID not found for {name.title()}', 1)
        
        if name.endswith('.exe'):  # 如果是exe文件
            response,status=self.execute_command(f'Start-Process {appid}')  # 启动进程
        else:
            response,status=self.execute_command(f'Start-Process shell:AppsFolder\\{appid}')  # 启动应用
        return response,status
    
    def switch_app(self,name:str='',handle:int=None):
        """切换应用程序 - 支持中文系统"""
        apps={app.name:app for app in [self.desktop_state.active_app]+self.desktop_state.apps if app is not None}  # 创建应用字典
        if not handle:  # 如果没有提供句柄
            matched_app:Optional[tuple[str,float]]=fuzzy_process.extractOne(name,list(apps.keys()),score_cutoff=70)  # 模糊匹配应用名
            if matched_app is None:  # 如果没有匹配
                if self.is_chinese_system:
                    available_apps = list(apps.keys())[:3]  # 显示前3个可用应用
                    return (f'应用程序 {name.title()} 未找到。\n可用应用: {", ".join(available_apps)}', 1)
                else:
                    return (f'Application {name.title()} not found.', 1)
            app_name,_=matched_app  # 解包匹配结果
            app=apps.get(app_name)  # 获取应用对象
            target_handle=app.handle  # 获取目标句柄
        else:  # 如果提供了句柄
            target=None  # 初始化目标应用
            for app in apps.values():  # 遍历所有应用
                if app.handle==handle:  # 如果句柄匹配
                    target=app  # 设置目标应用
                    break
            if target is None:  # 如果没有找到目标应用
                if self.is_chinese_system:
                    return (f'未找到句柄为 {handle} 的应用程序', 1)
                else:
                    return (f'Application with handle {handle} not found.', 1)
            app_name=target.name  # 获取应用名称
            target_handle=target.handle  # 获取目标句柄

        foreground_handle=GetForegroundWindow()  # 获取前台窗口句柄
        foreground_thread,_=win32process.GetWindowThreadProcessId(foreground_handle)  # 获取前台窗口线程ID
        target_thread,_=win32process.GetWindowThreadProcessId(target_handle)  # 获取目标窗口线程ID
        win32process.AttachThreadInput(foreground_thread,target_thread,True)  # 附加线程输入

        if IsIconic(target_handle):  # 如果窗口被最小化
            ShowWindow(target_handle, win32con.SW_RESTORE)  # 恢复窗口
            if self.is_chinese_system:
                content=f'{app_name.title()} 已从最小化状态恢复'  # 设置恢复消息
            else:
                content=f'{app_name.title()} restored from Minimized state.'  # 设置恢复消息
        else:  # 如果窗口正常
            SetForegroundWindow(target_handle)  # 设置前台窗口
            if self.is_chinese_system:
                content=f'已切换到 {app_name.title()} 窗口'  # 设置切换消息
            else:
                content=f'Switched to {app_name.title()} window.'  # 设置切换消息
            
        win32process.AttachThreadInput(foreground_thread,target_thread,False)  # 分离线程输入
        return content,0  # 返回结果
    
    def get_app_size(self,control:Control):
        """获取应用程序窗口大小"""
        window=control.BoundingRectangle  # 获取边界矩形
        if window.isempty():  # 如果矩形为空
            return Size(width=0,height=0)  # 返回零尺寸
        return Size(width=window.width(),height=window.height())  # 返回窗口尺寸
    
    def is_app_visible(self,app)->bool:
        """检查应用程序是否可见"""
        is_minimized=self.get_app_status(app)!=Status.MINIMIZED  # 检查是否未最小化
        size=self.get_app_size(app)  # 获取应用尺寸
        area=size.width*size.height  # 计算面积
        is_overlay=self.is_overlay_app(app)  # 检查是否为覆盖应用
        return not is_overlay and is_minimized and area>10  # 返回可见性判断
    
    def is_overlay_app(self,element:Control) -> bool:
        """检查是否为覆盖应用"""
        no_children = len(element.GetChildren()) == 0  # 检查是否有子元素
        is_name = "Overlay" in element.Name.strip()  # 检查名称是否包含Overlay
        return no_children or is_name  # 返回覆盖判断
        
    def get_apps(self) -> tuple[App|None,list[App]]:
        """获取所有应用程序列表"""
        try:
            sleep(0.5)  # 等待0.5秒
            desktop = GetRootControl()  # 获取桌面控件
            elements = desktop.GetChildren()  # 获取子元素
            apps = []  # 初始化应用列表
            for depth, element in enumerate(elements):  # 遍历所有元素
                if element.ClassName in EXCLUDED_APPS or element.ClassName in AVOIDED_APPS or self.is_overlay_app(element):  # 如果元素被排除
                    continue  # 跳过
                if element.ControlType in [ControlType.WindowControl, ControlType.PaneControl]:  # 如果是窗口或面板控件
                    status = self.get_app_status(element)  # 获取应用状态
                    size=self.get_app_size(element)  # 获取应用尺寸
                    apps.append(App(name=element.Name, depth=depth, status=status,size=size,handle=element.NativeWindowHandle))  # 添加应用到列表
        except Exception as ex:  # 捕获异常
            print(f"Error: {ex}")  # 打印错误信息
            apps = []  # 重置应用列表

        active_app=self.get_active_app(apps)  # 获取活动应用
        if active_app:  # 如果有活动应用
            apps.remove(active_app)  # 从列表中移除
        return (active_app,apps)  # 返回活动应用和应用列表
    
    def get_windows_version(self)->str:
        """获取Windows版本信息"""
        response,status=self.execute_command("(Get-CimInstance Win32_OperatingSystem).Caption")  # 执行PowerShell命令
        if status==0:  # 如果命令执行成功
            return response.strip()  # 返回版本信息
        return "Windows"  # 默认返回Windows
    
    def get_user_account_type(self)->str:
        """获取用户账户类型"""
        response,status=self.execute_command("(Get-LocalUser -Name $env:USERNAME).PrincipalSource")  # 执行PowerShell命令
        return "本地账户" if response.strip()=='Local' else "Microsoft账户" if status==0 else "本地账户"  # 根据响应判断账户类型
    
    def get_dpi_scaling(self):
        """获取DPI缩放比例"""
        user32 = ctypes.windll.user32  # 获取user32库
        dpi = user32.GetDpiForSystem()  # 获取系统DPI
        return dpi / 96.0  # 计算缩放比例
    
    def get_screen_size(self)->Size:
        """获取屏幕尺寸"""
        width,height=GetScreenSize()  # 获取屏幕尺寸
        return Size(width=width,height=height)  # 返回尺寸对象
    
    def screenshot_in_bytes(self,screenshot:PILImage)->bytes:
        """将截图转换为字节数据"""
        buffer=BytesIO()  # 创建字节流缓冲区
        screenshot.save(buffer,format='PNG')  # 保存为PNG格式
        return buffer.getvalue()  # 返回字节数据

    def get_screenshot(self,scale:float=0.7)->Image.Image:
        """获取屏幕截图"""
        screenshot=pyautogui.screenshot()  # 获取屏幕截图
        size=(screenshot.width*scale, screenshot.height*scale)  # 计算缩放后尺寸
        screenshot.thumbnail(size=size, resample=Image.Resampling.LANCZOS)  # 缩略图处理
        return screenshot  # 返回截图
    
    @contextmanager
    def auto_minimize(self):
        """自动最小化上下文管理器"""
        SW_MINIMIZE=6  # 最小化常量
        SW_RESTORE = 9  # 恢复常量
        try:
            handle = GetForegroundWindow()  # 获取前台窗口句柄
            ShowWindow(handle, SW_MINIMIZE)  # 最小化窗口
            yield  # 执行上下文代码
        finally:
            ShowWindow(handle, SW_RESTORE)  # 恢复窗口
