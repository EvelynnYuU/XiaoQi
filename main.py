# Windows-MCP 主程序文件
# 提供AI代理与Windows操作系统交互的MCP服务器

import os
import sys

# 设置控制台编码为UTF-8（Windows系统）
if sys.platform == "win32":
    # 设置控制台代码页为UTF-8
    os.system("chcp 65001 >nul 2>&1")
    # 设置环境变量
    os.environ['PYTHONIOENCODING'] = 'utf-8'
    # 重新配置标准输出编码
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    if hasattr(sys.stderr, 'reconfigure'):
        sys.stderr.reconfigure(encoding='utf-8')

from live_inspect.watch_cursor import WatchCursor  # 光标监控库
from contextlib import asynccontextmanager  # 异步上下文管理器
from fastmcp.utilities.types import Image  # FastMCP图像类型
from src.desktop.service import Desktop  # 桌面服务模块
from humancursor import SystemCursor  # 系统光标控制
from markdownify import markdownify  # HTML转Markdown
from textwrap import dedent  # 文本格式化
from fastmcp import FastMCP  # FastMCP框架
from typing import Literal  # 类型提示
import uiautomation as ua  # Windows UI自动化库
import pyautogui as pg  # 跨平台GUI自动化
import pyperclip as pc  # 剪贴板操作
import requests  # HTTP请求库
import asyncio  # 异步编程
import click  # 命令行界面

# 配置pyautogui参数
pg.FAILSAFE=False  # 禁用安全模式（防止鼠标移到角落时停止）
pg.PAUSE=1.0  # 设置操作间隔为1秒

# 初始化核心组件
desktop=Desktop()  # 桌面服务实例
cursor=SystemCursor()  # 光标控制实例
watch_cursor=WatchCursor()  # 光标监控实例
windows_version=desktop.get_windows_version()  # 获取Windows版本
default_language=desktop.get_default_language()  # 获取默认语言

# MCP服务器说明文档
instructions=dedent(f'''
Windows MCP服务器提供直接与{windows_version}桌面交互的工具，
从而能够代表用户操作桌面。
''')

@asynccontextmanager
async def lifespan(app: FastMCP):
    """服务器启动前运行初始化代码，关闭后运行清理代码"""
    try:
        watch_cursor.start()  # 启动光标监控
        await asyncio.sleep(1) # 模拟启动延迟
        yield
    finally:
        watch_cursor.stop()  # 停止光标监控

# 创建FastMCP实例
mcp=FastMCP(name='windows-mcp',instructions=instructions,lifespan=lifespan)

@mcp.tool(name='Launch-Tool', description='从Windows开始菜单按名称启动应用程序（例如："notepad"、"calculator"、"chrome"）')
def launch_tool(name: str) -> str:
    """启动应用程序工具"""
    response,status=desktop.launch_app(name.lower())  # 启动应用
    if status!=0:  # 如果启动失败
        return response
    consecutive_waits=2  # 连续等待次数
    for _ in range(consecutive_waits):  # 等待应用启动
        if not desktop.is_app_running(name):  # 检查应用是否在运行
            pg.sleep(1.0)  # 等待1秒
        else:
            return response
    return f'正在启动 {name.title()}，请等待加载完成。'
    
@mcp.tool(name='Powershell-Tool', description='执行PowerShell命令并返回输出结果和状态码')
def powershell_tool(command: str) -> str:
    """PowerShell命令执行工具"""
    response,status_code=desktop.execute_command(command)  # 执行命令
    return f'响应: {response}\n状态码: {status_code}'

@mcp.tool(name='State-Tool',description='捕获全面的桌面状态，包括用户界面使用的默认语言、聚焦/打开的应用程序、交互式UI元素（按钮、文本字段、菜单）、信息内容（文本、标签、状态）和可滚动区域。当use_vision=True时可选包含视觉截图。对于理解当前桌面上下文和可用的UI交互至关重要。')
def state_tool(use_vision:bool=False):
    """桌面状态捕获工具"""
    desktop_state=desktop.get_state(use_vision=use_vision)  # 获取桌面状态
    interactive_elements=desktop_state.tree_state.interactive_elements_to_string()  # 交互元素
    informative_elements=desktop_state.tree_state.informative_elements_to_string()  # 信息元素
    scrollable_elements=desktop_state.tree_state.scrollable_elements_to_string()  # 可滚动元素
    apps=desktop_state.apps_to_string()  # 应用程序列表
    active_app=desktop_state.active_app_to_string()  # 当前活动应用
    return [dedent(f'''
    用户默认语言:
    {default_language} 编码: {desktop.encoding}
                            
    聚焦的应用:
    {active_app}

    打开的应用:
    {apps}

    交互式元素列表:
    {interactive_elements or '未找到交互式元素。'}

    信息元素列表:
    {informative_elements or '未找到信息元素。'}

    可滚动元素列表:
    {scrollable_elements or '未找到可滚动元素。'}
    ''')]+([Image(data=desktop_state.screenshot,format='png')] if use_vision else [])
    
@mcp.tool(name='Clipboard-Tool',description='复制文本到剪贴板或检索当前剪贴板内容。使用"copy"模式和text参数进行复制，"paste"模式进行检索。')
def clipboard_tool(mode: Literal['copy', 'paste'], text: str = None)->str:
    """剪贴板操作工具"""
    if mode == 'copy':  # 复制模式
        if text:
            pc.copy(text)  # 复制文本到系统剪贴板
            return f'已将"{text}"复制到剪贴板'
        else:
            raise ValueError("未提供要复制的文本")
    elif mode == 'paste':  # 粘贴模式
        clipboard_content = pc.paste()  # 从系统剪贴板获取文本
        return f'剪贴板内容: "{clipboard_content}"'
    else:
        raise ValueError('无效模式。请使用"copy"或"paste"。')

@mcp.tool(name='Click-Tool',description='在特定坐标处点击UI元素。支持左/右/中鼠标按钮和单击/双击/三击。使用State-Tool输出的坐标。')
def click_tool(loc:list[int],button:Literal['left','right','middle']='left',clicks:int=1)->str:
    """鼠标点击工具"""
    if len(loc) != 2:  # 验证坐标格式
        raise ValueError("位置必须是包含2个整数的列表 [x, y]")
    x,y=loc[0],loc[1]  # 提取坐标
    control=desktop.get_element_under_cursor()  # 获取光标下的元素
    pg.click(x=x,y=y,button=button,clicks=click,duration=0.2)  # 执行点击
    num_clicks={1:'单击',2:'双击',3:'三击'}  # 点击次数映射
    return f'在{control.Name}元素上{num_clicks.get(clicks)} {button}点击，控件类型{control.ControlTypeName}，坐标({x},{y})。'

@mcp.tool(name='Type-Tool',description='在输入字段、文本区域或聚焦元素中输入文本。设置clear=True替换现有文本，False追加。首先点击目标元素坐标。')
def type_tool(loc:list[int],text:str,clear:bool=False,press_enter:bool=False)->str:
    """文本输入工具"""
    if len(loc) != 2:  # 验证坐标格式
        raise ValueError("位置必须是包含2个整数的列表 [x, y]")
    x,y=loc[0],loc[1]  # 提取坐标
    pg.leftClick(x=x, y=y,duration=0.2)  # 点击目标位置
    control=desktop.get_element_under_cursor()  # 获取光标下的元素

    if clear=='True':  # 如果需要清除现有文本
        pg.hotkey('ctrl','a')  # 全选
        pg.press('backspace')  # 删除

    pg.typewrite(text,interval=0.1)  # 输入文本
    
    if press_enter:  # 如果需要按回车
        pg.press('enter')
    return f'在{control.Name}元素上输入{text}，控件类型{control.ControlTypeName}，坐标({x},{y})。'

@mcp.tool(name='Resize-Tool',description='将活动应用程序窗口（例如："notepad"、"calculator"、"chrome"等）调整为特定大小（宽x高）或移动到特定位置（X,Y）。')
def resize_tool(size:list[int]=None,loc:list[int]=None)->str:
    """窗口调整工具"""
    if size is not None and len(size) != 2:  # 验证大小格式
        raise ValueError("大小必须是包含2个整数的列表 [width, height]")
    if loc is not None and len(loc) != 2:  # 验证位置格式
        raise ValueError("位置必须是包含2个整数的列表 [x, y]")
    size_tuple = tuple(size) if size is not None else None  # 转换为元组
    loc_tuple = tuple(loc) if loc is not None else None  # 转换为元组
    response,_=desktop.resize_app(size_tuple,loc_tuple)  # 调整应用窗口
    return response

@mcp.tool(name='Switch-Tool',description='切换到特定的应用程序窗口（例如："notepad"、"calculator"、"chrome"等）并将其置于前台。')
def switch_tool(name: str) -> str:
    """应用切换工具"""
    response,status=desktop.switch_app(name)  # 切换应用
    return response

@mcp.tool(name='Scroll-Tool',description='在特定坐标或当前鼠标位置滚动。使用wheel_times控制滚动量（1轮约3-5行）。对于导航列表、网页和长内容至关重要。')
def scroll_tool(loc:list[int]=None,type:Literal['horizontal','vertical']='vertical',direction:Literal['up','down','left','right']='down',wheel_times:int=1)->str:
    """滚动工具"""
    if loc:  # 如果指定了位置
        if len(loc) != 2:  # 验证坐标格式
            raise ValueError("位置必须是包含2个整数的列表 [x, y]")
        x,y=loc[0],loc[1]  # 提取坐标
        pg.moveTo(x, y)  # 移动鼠标到指定位置
    match type:  # 根据滚动类型执行
        case 'vertical':  # 垂直滚动
            match direction:
                case 'up':  # 向上滚动
                    ua.WheelUp(wheel_times)
                case 'down':  # 向下滚动
                    ua.WheelDown(wheel_times)
                case _:
                    return '无效方向。请使用"up"或"down"。'
        case 'horizontal':  # 水平滚动
            match direction:
                case 'left':  # 向左滚动
                    pg.keyDown('Shift')  # 按住Shift键
                    pg.sleep(0.05)
                    ua.WheelUp(wheel_times)
                    pg.sleep(0.05)
                    pg.keyUp('Shift')  # 释放Shift键
                case 'right':  # 向右滚动
                    pg.keyDown('Shift')  # 按住Shift键
                    pg.sleep(0.05)
                    ua.WheelDown(wheel_times)
                    pg.sleep(0.05)
                    pg.keyUp('Shift')  # 释放Shift键
                case _:
                    return '无效方向。请使用"left"或"right"。'
        case _:
            return '无效类型。请使用"horizontal"或"vertical"。'
    return f'滚动{type} {direction} {wheel_times}次。'

@mcp.tool(name='Drag-Tool',description='从源坐标到目标坐标的拖拽操作。用于移动文件、调整窗口大小或拖拽交互。')
def drag_tool(from_loc:list[int],to_loc:list[int])->str:
    """拖拽工具"""
    if len(from_loc) != 2:  # 验证起始位置格式
        raise ValueError("from_loc必须是包含2个整数的列表 [x, y]")
    if len(to_loc) != 2:  # 验证目标位置格式
        raise ValueError("to_loc必须是包含2个整数的列表 [x, y]")
    x1,y1=from_loc[0],from_loc[1]  # 起始坐标
    x2,y2=to_loc[0],to_loc[1]  # 目标坐标
    pg.moveTo(x1, y1)  # 移动到起始位置
    pg.dragTo(x2, y2, duration=0.5)  # 执行拖拽
    control=desktop.get_element_under_cursor()  # 获取光标下的元素
    return f'拖拽{control.Name}元素，控件类型{control.ControlTypeName}，从({x1},{y1})到({x2},{y2})。'

@mcp.tool(name='Move-Tool',description='将鼠标光标移动到特定坐标而不点击。用于悬停在元素上或在其他操作前定位光标。')
def move_tool(to_loc:list[int])->str:
    """鼠标移动工具"""
    if len(to_loc) != 2:  # 验证坐标格式
        raise ValueError("to_loc必须是包含2个整数的列表 [x, y]")
    x,y=to_loc[0],to_loc[1]  # 提取坐标
    pg.moveTo(x, y)  # 移动鼠标
    return f'鼠标指针已移动到({x},{y})。'

@mcp.tool(name='Shortcut-Tool',description='使用按键组合执行键盘快捷键。传递按键列表（例如：["ctrl", "c"]用于复制，["alt", "tab"]用于应用切换，["win", "r"]用于运行对话框）。')
def shortcut_tool(shortcut:list[str]):
    """快捷键工具"""
    pg.hotkey(*shortcut)  # 执行快捷键组合
    return f"已按下 {'+'.join(shortcut)}。"

@mcp.tool(name='Key-Tool',description='按下单个键盘按键。支持特殊键如"enter"、"escape"、"tab"、"space"、"backspace"、"delete"、方向键（"up"、"down"、"left"、"right"）、功能键（"f1"-"f12"）。')
def key_tool(key:str='')->str:
    """按键工具"""
    pg.press(key)  # 按下指定按键
    return f'已按下按键 {key}。'

@mcp.tool(name='Wait-Tool',description='暂停执行指定的秒数。用于等待应用程序加载、动画完成或在操作之间添加延迟。')
def wait_tool(duration:int)->str:
    """等待工具"""
    pg.sleep(duration)  # 暂停执行
    return f'已等待 {duration} 秒。'

@mcp.tool(name='Scrape-Tool',description='获取并转换网页内容为markdown格式。提供包含协议（http/https）的完整URL。返回适合分析的结构化文本内容。')
def scrape_tool(url:str)->str:
    """网页抓取工具"""
    response=requests.get(url,timeout=10)  # 获取网页内容
    html=response.text  # 获取HTML文本
    content=markdownify(html=html)  # 转换为Markdown格式
    return f'已抓取整个网页的内容:\n{content}'


# 命令行参数处理
@click.command()
@click.option(
    "--transport",
    help="MCP服务器使用的传输层。",
    type=click.Choice(['stdio','sse','streamable-http']),
    default='stdio'
)
@click.option(
    "--host",
    help="绑定SSE/Streamable HTTP服务器的主机。",
    default="localhost",
    type=str,
    show_default=True
)
@click.option(
    "--port",
    help="绑定SSE/Streamable HTTP服务器的端口。",
    default=8000,
    type=int,
    show_default=True
)
def main(transport, host, port):
    """主函数 - 启动MCP服务器"""
    if transport=='stdio':  # 标准输入输出传输
        mcp.run()
    else:  # HTTP传输
        mcp.run(transport=transport,host=host,port=port)

if __name__ == "__main__":
    main()  # 启动程序