# UI树数据模型模块
# 定义UI元素树相关的数据结构和视图

from dataclasses import dataclass,field  # 数据类装饰器
from tabulate import tabulate  # 表格格式化

@dataclass
class TreeState:
    """UI树状态数据类 - 包含所有UI元素节点"""
    interactive_nodes:list['TreeElementNode']=field(default_factory=list)  # 交互式节点列表
    informative_nodes:list['TextElementNode']=field(default_factory=list)  # 信息节点列表
    scrollable_nodes:list['ScrollElementNode']=field(default_factory=list)  # 可滚动节点列表

    def interactive_elements_to_string(self) -> str:
        """将交互式元素转换为表格字符串"""
        if not self.interactive_nodes:  # 如果没有交互式节点
            return "无交互式元素"
        headers = ["标签", "应用名称", "控件类型", "名称", "值", "快捷键", "坐标"]  # 表头
        rows = [node.to_row(idx) for idx, node in enumerate(self.interactive_nodes)]  # 生成行数据
        return tabulate(rows, headers=headers, tablefmt="github")  # 返回格式化表格

    def informative_elements_to_string(self) -> str:
        """将信息元素转换为表格字符串"""
        if not self.informative_nodes:  # 如果没有信息节点
            return "无信息元素"
        headers = ["应用名称", "名称"]  # 表头
        rows = [node.to_row() for node in self.informative_nodes]  # 生成行数据
        return tabulate(rows, headers=headers, tablefmt="github")  # 返回格式化表格

    def scrollable_elements_to_string(self) -> str:
        """将可滚动元素转换为表格字符串"""
        if not self.scrollable_nodes:  # 如果没有可滚动节点
            return "无可滚动元素"
        headers = [
            "标签", "应用名称", "控件类型", "名称", "坐标",
            "水平可滚动", "水平滚动百分比(%)", "垂直可滚动", "垂直滚动百分比(%)", "是否聚焦"
        ]  # 表头
        base_index = len(self.interactive_nodes)  # 基础索引
        rows = [node.to_row(idx, base_index) for idx, node in enumerate(self.scrollable_nodes)]  # 生成行数据
        return tabulate(rows, headers=headers, tablefmt="github")  # 返回格式化表格
    
@dataclass
class BoundingBox:
    """边界框数据类 - 定义UI元素的边界信息"""
    left:int  # 左边界
    top:int  # 上边界
    right:int  # 右边界
    bottom:int  # 下边界
    width:int  # 宽度
    height:int  # 高度

    def xywh_to_string(self):
        """将边界框转换为XYWH格式字符串"""
        return f'({self.left},{self.top},{self.width},{self.height})'
    
    def xyxy_to_string(self):
        """将边界框转换为XYXY格式字符串"""
        x1,y1,x2,y2=self.convert_xywh_to_xyxy()  # 转换坐标格式
        return f'({x1},{y1},{x2},{y2})'
    
    def convert_xywh_to_xyxy(self)->tuple[int,int,int,int]:
        """将XYWH格式转换为XYXY格式"""
        x1,y1=self.left,self.top  # 左上角坐标
        x2,y2=self.left+self.width,self.top+self.height  # 右下角坐标
        return x1,y1,x2,y2

@dataclass
class Center:
    """中心点数据类 - 定义UI元素的中心坐标"""
    x:int  # X坐标
    y:int  # Y坐标

    def to_string(self)->str:
        """将中心点转换为字符串"""
        return f'({self.x},{self.y})'

@dataclass
class TreeElementNode:
    """UI树元素节点数据类 - 表示可交互的UI元素"""
    name: str  # 元素名称
    control_type: str  # 控件类型
    value:str  # 元素值
    shortcut: str  # 快捷键
    bounding_box: BoundingBox  # 边界框
    center: Center  # 中心点
    app_name: str  # 应用名称

    def to_row(self, index: int):
        """将节点转换为表格行数据"""
        return [index, self.app_name, self.control_type, self.name, self.value, self.shortcut, self.center.to_string()]


@dataclass
class TextElementNode:
    """文本元素节点数据类 - 表示信息性文本元素"""
    name: str  # 文本内容
    app_name: str  # 应用名称

    def to_row(self):
        """将节点转换为表格行数据"""
        return [self.app_name, self.name]


@dataclass
class ScrollElementNode:
    """滚动元素节点数据类 - 表示可滚动的UI元素"""
    name: str  # 元素名称
    control_type: str  # 控件类型
    app_name: str  # 应用名称
    bounding_box: BoundingBox  # 边界框
    center: Center  # 中心点
    horizontal_scrollable: bool  # 是否可水平滚动
    horizontal_scroll_percent: float  # 水平滚动百分比
    vertical_scrollable: bool  # 是否可垂直滚动
    vertical_scroll_percent: float  # 垂直滚动百分比
    is_focused: bool  # 是否聚焦

    def to_row(self, index: int, base_index: int):
        """将节点转换为表格行数据"""
        return [
            base_index + index,  # 标签索引
            self.app_name,  # 应用名称
            self.control_type,  # 控件类型
            self.name,  # 元素名称
            self.center.to_string(),  # 坐标
            self.horizontal_scrollable,  # 水平可滚动
            self.horizontal_scroll_percent,  # 水平滚动百分比
            self.vertical_scrollable,  # 垂直可滚动
            self.vertical_scroll_percent,  # 垂直滚动百分比
            self.is_focused  # 是否聚焦
        ]
