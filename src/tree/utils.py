# UI树工具函数模块
# 提供UI元素操作相关的工具函数

import random  # 随机数生成
from uiautomation import Control  # UI自动化控件

def random_point_within_bounding_box(node: Control, scale_factor: float = 1.0) -> tuple[int, int]:
    """
    在缩放的边界框内生成随机点
    
    参数:
        node (Control): 具有边界矩形的节点
        scale_factor (float, 可选): 缩放边界框的因子，默认为1.0
    
    返回:
        tuple: 缩放边界框内的随机点坐标 (x, y)
    """
    box = node.BoundingRectangle  # 获取边界矩形
    scaled_width = int(box.width() * scale_factor)  # 计算缩放后的宽度
    scaled_height = int(box.height() * scale_factor)  # 计算缩放后的高度
    scaled_left = box.left + (box.width() - scaled_width) // 2  # 计算缩放后的左边界
    scaled_top = box.top + (box.height() - scaled_height) // 2  # 计算缩放后的上边界
    x = random.randint(scaled_left, scaled_left + scaled_width)  # 生成随机X坐标
    y = random.randint(scaled_top, scaled_top + scaled_height)  # 生成随机Y坐标
    return (x, y)  # 返回随机点坐标