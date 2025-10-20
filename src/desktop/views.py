# 桌面数据模型模块
# 定义桌面状态相关的数据结构和视图

from src.tree.views import TreeState  # UI树状态
from typing import Optional  # 类型提示
from dataclasses import dataclass  # 数据类装饰器
from tabulate import tabulate  # 表格格式化
from enum import Enum  # 枚举类

class Browser(Enum):
    """浏览器类型枚举"""
    CHROME='Chrome'  # Chrome浏览器
    EDGE='Edge'  # Edge浏览器
    FIREFOX='Firefox'  # Firefox浏览器

class Status(Enum):
    """应用程序状态枚举"""
    MAXIMIZED='Maximized'  # 最大化
    MINIMIZED='Minimized'  # 最小化
    NORMAL='Normal'  # 正常
    HIDDEN='Hidden'  # 隐藏


@dataclass
class App:
    """应用程序数据类 - 表示一个应用程序实例"""
    name:str  # 应用名称
    depth:int  # 深度层级
    status:Status  # 应用状态
    size:'Size'  # 应用大小
    handle: int  # 窗口句柄
    
    def to_row(self):
        """将应用信息转换为表格行数据"""
        return [self.name, self.depth, self.status.value, self.size.width, self.size.height, self.handle]

@dataclass
class Size:
    """大小数据类 - 定义宽度和高度"""
    width:int  # 宽度
    height:int  # 高度

    def to_string(self):
        """将大小转换为字符串"""
        return f'({self.width},{self.height})'

@dataclass
class DesktopState:
    """桌面状态数据类 - 包含完整的桌面状态信息"""
    apps:list[App]  # 应用程序列表
    active_app:Optional[App]  # 当前活动应用
    screenshot:bytes|None  # 截图数据
    tree_state:TreeState  # UI树状态

    def active_app_to_string(self):
        """将活动应用转换为表格字符串"""
        if self.active_app is None:  # 如果没有活动应用
            return '未找到活动应用'
        headers = ["名称", "深度", "状态", "宽度", "高度", "句柄"]  # 表头
        return tabulate([self.active_app.to_row()], headers=headers, tablefmt="github")  # 返回格式化表格

    def apps_to_string(self):
        """将应用程序列表转换为表格字符串"""
        if not self.apps:  # 如果没有应用程序
            return '后台无运行的应用'
        headers = ["名称", "深度", "状态", "宽度", "高度", "句柄"]  # 表头
        rows = [app.to_row() for app in self.apps]  # 生成行数据
        return tabulate(rows, headers=headers, tablefmt="github")  # 返回格式化表格