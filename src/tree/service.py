# UI树服务模块
# 提供UI元素树遍历、状态获取和截图标注功能

from src.tree.config import INTERACTIVE_CONTROL_TYPE_NAMES,INFORMATIVE_CONTROL_TYPE_NAMES, DEFAULT_ACTIONS, THREAD_MAX_RETRIES  # UI树配置
from src.tree.views import TreeElementNode, TextElementNode, ScrollElementNode, Center, BoundingBox, TreeState  # UI树数据模型
from uiautomation import GetRootControl,Control,ImageControl,ScrollPattern,WindowControl  # UI自动化库
from concurrent.futures import ThreadPoolExecutor, as_completed  # 并发执行
from src.tree.utils import random_point_within_bounding_box  # 工具函数
from src.desktop.config import AVOIDED_APPS, EXCLUDED_APPS  # 桌面配置
from PIL import Image, ImageFont, ImageDraw  # 图像处理
from typing import TYPE_CHECKING  # 类型检查
from time import sleep  # 时间延迟
import random  # 随机数生成

if TYPE_CHECKING:
    from src.desktop.service import Desktop
    
class Tree:
    """UI树服务类 - 管理UI元素树遍历和状态获取"""
    
    def __init__(self,desktop:'Desktop'):
        """初始化UI树服务"""
        self.desktop=desktop  # 桌面服务实例
        self.screen_size=self.desktop.get_screen_size()  # 屏幕尺寸

    def get_state(self)->TreeState:
        """获取UI树状态"""
        sleep(0.1)  # 短暂延迟
        # 获取桌面根控件
        root=GetRootControl()
        interactive_nodes,informative_nodes,scrollable_nodes=self.get_appwise_nodes(node=root)  # 获取应用级节点
        return TreeState(interactive_nodes=interactive_nodes,informative_nodes=informative_nodes,scrollable_nodes=scrollable_nodes)  # 返回树状态

    def get_appwise_nodes(self,node:Control) -> tuple[list[TreeElementNode],list[TextElementNode],list[ScrollElementNode]]:
        """获取应用级UI节点"""
        apps:list[Control]=[]  # 应用列表
        found_foreground_app=False  # 是否找到前台应用
        # EXCLUDED_APPS.discard('Progman')  # 可选：移除程序管理器排除
        for app in node.GetChildren():  # 遍历子控件
            if app.ClassName in EXCLUDED_APPS:  # 如果是排除的应用
                apps.append(app)
            elif app.ClassName not in AVOIDED_APPS and self.desktop.is_app_visible(app):  # 如果是可见应用
                if not found_foreground_app:  # 如果还没找到前台应用
                    apps.append(app)
                    found_foreground_app=True

        interactive_nodes, informative_nodes, scrollable_nodes = [], [], []  # 初始化节点列表

        with ThreadPoolExecutor() as executor:  # 使用线程池执行器
            retry_counts = {app: 0 for app in apps}  # 重试计数
            future_to_app = {executor.submit(self.get_nodes, app, self.desktop.is_app_browser(app)): app for app in apps}  # 提交任务
            while future_to_app:  # 持续运行直到没有待处理的任务
                for future in as_completed(list(future_to_app)):  # 处理完成的任务
                    app = future_to_app.pop(future)  # 移除已完成的任务
                    try:
                        result = future.result()  # 获取结果
                        if result:  # 如果有结果
                            element_nodes, text_nodes, scroll_nodes = result  # 解包结果
                            interactive_nodes.extend(element_nodes)  # 添加交互节点
                            informative_nodes.extend(text_nodes)  # 添加信息节点
                            scrollable_nodes.extend(scroll_nodes)  # 添加滚动节点
                    except Exception as e:  # 处理异常
                        retry_counts[app] += 1  # 增加重试计数
                        try:
                            app_name = app.Name
                        except:
                            app_name = "未知应用"
                        print(f"处理节点 {app_name} 时出错，重试次数 {retry_counts[app]}\n错误: {e}")
                        if retry_counts[app] < THREAD_MAX_RETRIES:  # 如果未达到最大重试次数
                            new_future = executor.submit(self.get_nodes, app, self.desktop.is_app_browser(app))  # 重新提交任务
                            future_to_app[new_future] = app
                        else:
                            print(f"节点 {app_name} 在 {THREAD_MAX_RETRIES} 次重试后完全失败")
        return interactive_nodes,informative_nodes,scrollable_nodes

    def get_nodes(self, node: Control, is_browser=False) -> tuple[list[TreeElementNode],list[TextElementNode],list[ScrollElementNode]]:
        """获取UI节点 - 递归遍历UI树并识别不同类型的元素"""
        
        def is_element_visible(node:Control,threshold:int=0):
            """检查元素是否可见"""
            is_control=node.IsControlElement  # 是否为控件元素
            box=node.BoundingRectangle  # 边界矩形
            if box.isempty():  # 如果边界为空
                return False
            width=box.width()  # 宽度
            height=box.height()  # 高度
            area=width*height  # 面积
            is_offscreen=(not node.IsOffscreen) or node.ControlTypeName in ['EditControl']  # 是否在屏幕外
            return area > threshold and is_offscreen and is_control  # 返回可见性判断
    
        def is_element_enabled(node:Control):
            """检查元素是否启用"""
            try:
                return node.IsEnabled  # 返回元素是否启用
            except Exception:
                return False  # 异常时返回False
            
        def is_default_action(node:Control):
            """检查元素是否有默认操作"""
            legacy_pattern=node.GetLegacyIAccessiblePattern()  # 获取传统可访问性模式
            default_action=legacy_pattern.DefaultAction.title()  # 获取默认操作
            if default_action in DEFAULT_ACTIONS:  # 检查是否在默认操作列表中
                return True
            return False
        
        def is_element_image(node:Control):
            """检查元素是否为图像"""
            if isinstance(node,ImageControl):  # 如果是图像控件
                if node.LocalizedControlType=='graphic' or not node.IsKeyboardFocusable:  # 如果是图形或不可键盘聚焦
                    return True
            return False
        
        def is_element_text(node:Control):
            """检查元素是否为文本"""
            try:
                if node.ControlTypeName in INFORMATIVE_CONTROL_TYPE_NAMES:  # 如果是信息控件类型
                    if is_element_visible(node) and is_element_enabled(node) and not is_element_image(node):  # 如果可见、启用且不是图像
                        return True
            except Exception:
                return False
            return False
        
        def is_element_scrollable(node:Control):
            """检查元素是否可滚动"""
            try:
                scroll_pattern:ScrollPattern=node.GetScrollPattern()  # 获取滚动模式
                return scroll_pattern.VerticallyScrollable or scroll_pattern.HorizontallyScrollable  # 返回是否可滚动
            except Exception:
                return False
            
        def is_keyboard_focusable(node:Control):
            """检查元素是否可键盘聚焦"""
            try:
                if node.ControlTypeName in set(['EditControl','ButtonControl','CheckBoxControl','RadioButtonControl','TabItemControl']):  # 如果是特定控件类型
                    return True
                return node.IsKeyboardFocusable  # 返回键盘聚焦状态
            except Exception:
                return False
            
        def element_has_child_element(node:Control,control_type:str,child_control_type:str):
            """检查元素是否有特定类型的子元素"""
            if node.LocalizedControlType==control_type:  # 如果控件类型匹配
                first_child=node.GetFirstChildControl()  # 获取第一个子控件
                if first_child is None:  # 如果没有子控件
                    return False
                return first_child.LocalizedControlType==child_control_type  # 返回子控件类型是否匹配
            
        def group_has_no_name(node:Control):
            """检查组控件是否没有名称"""
            try:
                if node.ControlTypeName=='GroupControl':  # 如果是组控件
                    if not node.Name.strip():  # 如果名称为空
                        return True
                return False
            except Exception:
                return False
            
        def is_element_interactive(node:Control):
            """检查元素是否可交互"""
            try:
                if is_browser and node.ControlTypeName in set(['DataItemControl','ListItemControl']) and not is_keyboard_focusable(node):  # 浏览器中的数据项控件且不可键盘聚焦
                    return False
                elif not is_browser and node.ControlTypeName=="ImageControl" and is_keyboard_focusable(node):  # 非浏览器中的图像控件且可键盘聚焦
                    return True
                elif node.ControlTypeName in INTERACTIVE_CONTROL_TYPE_NAMES:  # 如果是交互式控件类型
                    return is_element_visible(node) and is_element_enabled(node) and (not is_element_image(node) or is_keyboard_focusable(node))  # 返回交互性判断
                elif is_browser and node.ControlTypeName=='GroupControl':  # 浏览器中的组控件
                    return is_element_visible(node) and is_element_enabled(node) and (is_default_action(node) or is_keyboard_focusable(node))  # 返回交互性判断
                # elif node.ControlTypeName=='GroupControl' and not is_browser:
                #     if is_element_visible and is_element_enabled(node) and is_default_action(node):
                #         return True
            except Exception:
                return False
            return False
        
        def dom_correction(node:Control):
            """DOM修正函数 - 修正浏览器DOM元素的交互性判断"""
            if element_has_child_element(node,'list item','link') or element_has_child_element(node,'item','link'):  # 如果列表项包含链接
                dom_interactive_nodes.pop()  # 移除最后一个节点
                return None
            elif node.ControlTypeName=='GroupControl':  # 如果是组控件
                dom_interactive_nodes.pop()  # 移除最后一个节点
                if is_keyboard_focusable(node):  # 如果可键盘聚焦
                    child=node  # 设置子节点
                    try:
                        while child.GetFirstChildControl() is not None:  # 遍历子控件
                            if child.ControlTypeName in INTERACTIVE_CONTROL_TYPE_NAMES:  # 如果是交互式控件
                                return None
                            child=child.GetFirstChildControl()  # 获取下一个子控件
                    except Exception:
                        return None
                    if child.ControlTypeName!='TextControl':  # 如果不是文本控件
                        return None
                    box = node.BoundingRectangle  # 获取边界矩形
                    legacy_pattern=node.GetLegacyIAccessiblePattern()  # 获取传统可访问性模式
                    value=legacy_pattern.Value  # 获取值
                    x,y=box.xcenter(),box.ycenter()  # 获取中心坐标
                    center = Center(x=x,y=y)  # 创建中心点
                    dom_interactive_nodes.append(TreeElementNode(  # 添加交互节点
                        name=child.Name.strip(),  # 子节点名称
                        control_type=node.LocalizedControlType,  # 控件类型
                        value=value,  # 值
                        shortcut=node.AcceleratorKey,  # 快捷键
                        bounding_box=BoundingBox(  # 边界框
                            left=box.left,
                            top=box.top,
                            right=box.right,
                            bottom=box.bottom,
                            width=box.width(),
                            height=box.height()
                        ),
                        center=center,  # 中心点
                        app_name=app_name  # 应用名称
                    ))
            elif element_has_child_element(node,'link','heading'):  # 如果链接包含标题
                dom_interactive_nodes.pop()  # 移除最后一个节点
                node=node.GetFirstChildControl()  # 获取第一个子控件
                control_type='link'  # 设置控件类型为链接
                box = node.BoundingRectangle  # 获取边界矩形
                legacy_pattern=node.GetLegacyIAccessiblePattern()  # 获取传统可访问性模式
                value=legacy_pattern.Value  # 获取值
                x,y=box.xcenter(),box.ycenter()  # 获取中心坐标
                center = Center(x=x,y=y)  # 创建中心点
                dom_interactive_nodes.append(TreeElementNode(  # 添加交互节点
                    name=node.Name.strip(),  # 节点名称
                    control_type=control_type,  # 控件类型
                    value=node.Name.strip(),  # 值
                    shortcut=node.AcceleratorKey,  # 快捷键
                    bounding_box=BoundingBox(  # 边界框
                        left=box.left,
                        top=box.top,
                        right=box.right,
                        bottom=box.bottom,
                        width=box.width(),
                        height=box.height()
                    ),
                    center=center,  # 中心点
                    app_name=app_name  # 应用名称
                ))
            
        def tree_traversal(node: Control,is_dom=False,is_dialog=False):
            """树遍历函数 - 递归遍历UI树并识别不同类型的元素"""
            # 检查跳过非交互式节点
            if node.IsOffscreen and (node.ControlTypeName not in set(["EditControl","TitleBarControl"])) and node.ClassName not in set(["Popup","Windows.UI.Core.CoreComponentInputSource"]):  # 如果节点在屏幕外且不是特定类型
                return None
            
            if is_element_scrollable(node):  # 如果是可滚动元素
                scroll_pattern:ScrollPattern=node.GetScrollPattern()  # 获取滚动模式
                box = node.BoundingRectangle  # 获取边界矩形
                # 获取中心点
                x,y=random_point_within_bounding_box(node=node,scale_factor=0.8)  # 获取随机点
                center = Center(x=x,y=y)  # 创建中心点
                scrollable_nodes.append(ScrollElementNode(  # 添加可滚动节点
                    name=node.Name.strip() or node.LocalizedControlType.capitalize() or "''",  # 节点名称
                    app_name=app_name,  # 应用名称
                    control_type=node.LocalizedControlType.title(),  # 控件类型
                    bounding_box=BoundingBox(  # 边界框
                        left=box.left,
                        top=box.top,
                        right=box.right,
                        bottom=box.bottom,
                        width=box.width(),
                        height=box.height()
                    ),
                    center=center,  # 中心点
                    horizontal_scrollable=scroll_pattern.HorizontallyScrollable,  # 水平可滚动
                    horizontal_scroll_percent=scroll_pattern.HorizontalScrollPercent if scroll_pattern.HorizontallyScrollable else 0,  # 水平滚动百分比
                    vertical_scrollable=scroll_pattern.VerticallyScrollable,  # 垂直可滚动
                    vertical_scroll_percent=scroll_pattern.VerticalScrollPercent if scroll_pattern.VerticallyScrollable else 0,  # 垂直滚动百分比
                    is_focused=node.HasKeyboardFocus  # 是否聚焦
                ))
            elif is_element_interactive(node):  # 如果是交互式元素
                legacy_pattern=node.GetLegacyIAccessiblePattern()  # 获取传统可访问性模式
                value=legacy_pattern.Value.strip() if legacy_pattern.Value is not None else ""  # 获取值
                name=node.Name.strip()  # 获取名称
                box = node.BoundingRectangle  # 获取边界矩形
                x,y=box.xcenter(),box.ycenter()  # 获取中心坐标
                center = Center(x=x,y=y)  # 创建中心点
                tree_node=TreeElementNode(  # 创建树节点
                        name=name,  # 名称
                        control_type=node.LocalizedControlType.title(),  # 控件类型
                        value=value,  # 值
                        shortcut=node.AcceleratorKey,  # 快捷键
                        bounding_box=BoundingBox(  # 边界框
                            left=box.left,
                            top=box.top,
                            right=box.right,
                            bottom=box.bottom,
                            width=box.width(),
                            height=box.height()
                        ),
                        center=center,  # 中心点
                        app_name=app_name  # 应用名称
                    )
                if is_browser and is_dom:  # 如果是浏览器DOM模式
                    dom_interactive_nodes.append(tree_node)  # 添加到DOM交互节点
                    dom_correction(node=node)  # 执行DOM修正
                else:
                    interactive_nodes.append(tree_node)  # 添加到交互节点
            elif is_element_text(node):  # 如果是文本元素
                informative_nodes.append(TextElementNode(  # 添加信息节点
                    name=node.Name.strip() or "''",  # 文本内容
                    app_name=app_name  # 应用名称
                ))
            
            children=list(filter(lambda x: not is_browser and isinstance(x,WindowControl),node.GetChildren())) or node.GetChildren()  # 获取子控件
            # 递归检查所有子控件
            for child in children:  # 遍历子控件
                if is_browser and child.ClassName == "Chrome_RenderWidgetHostHWND":  # 如果是Chrome渲染控件
                    # 进入DOM子树
                    tree_traversal(child, is_dom=True, is_dialog=is_dialog)  # 递归遍历DOM
                elif isinstance(child,WindowControl):  # 如果是窗口控件
                    if not (is_keyboard_focusable(child) or child.IsOffscreen):  # 如果不可键盘聚焦且不在屏幕外
                        if is_dom:  # 如果是DOM模式
                            bounding_box=child.BoundingRectangle  # 获取边界矩形
                            if bounding_box.width() > 0.6*self.screen_size.width:  # 如果窗口覆盖大部分屏幕
                                # 因为这个窗口元素覆盖了大部分屏幕
                                dom_interactive_nodes.clear()  # 清空DOM交互节点
                        else:
                            interactive_nodes.clear()  # 清空交互节点
                    # 进入对话框子树
                    tree_traversal(child, is_dom=is_dom, is_dialog=True)  # 递归遍历对话框
                else:
                    # 普通非对话框子控件
                    tree_traversal(child, is_dom=is_dom, is_dialog=is_dialog)  # 递归遍历子控件

        interactive_nodes, dom_interactive_nodes, informative_nodes, scrollable_nodes = [], [], [],[]
        app_name=node.Name.strip()  # 获取应用名称
        match node.ClassName:  # 根据类名设置应用名称
            case "Progman":  # 程序管理器
                app_name="Desktop"
            case 'Shell_TrayWnd'|'Shell_SecondaryTrayWnd':  # 任务栏窗口
                app_name="Taskbar"
            case 'Microsoft.UI.Content.PopupWindowSiteBridge':  # Microsoft UI弹窗桥接
                app_name="Context Menu"
            case _:  # 其他情况
                pass
        tree_traversal(node,is_dom=False,is_dialog=False)  # 开始树遍历
        interactive_nodes.extend(dom_interactive_nodes)  # 合并DOM交互节点
        return (interactive_nodes,informative_nodes,scrollable_nodes)  # 返回所有节点
    
    def get_random_color(self):
        """生成随机颜色"""
        return "#{:06x}".format(random.randint(0, 0xFFFFFF))  # 生成6位十六进制颜色

    def annotated_screenshot(self, nodes: list[TreeElementNode],scale:float=0.7) -> Image.Image:
        """生成带标注的截图"""
        screenshot = self.desktop.get_screenshot(scale=scale)  # 获取截图
        sleep(0.10)  # 短暂延迟
        # 添加内边距
        padding = 20  # 内边距大小
        width = screenshot.width + (2 * padding)  # 计算新宽度
        height = screenshot.height + (2 * padding)  # 计算新高度
        padded_screenshot = Image.new("RGB", (width, height), color=(255, 255, 255))  # 创建白色背景
        padded_screenshot.paste(screenshot, (padding, padding))  # 粘贴截图

        draw = ImageDraw.Draw(padded_screenshot)  # 创建绘图对象
        font_size = 12  # 字体大小
        try:
            font = ImageFont.truetype('arial.ttf', font_size)  # 尝试加载Arial字体
        except IOError:
            font = ImageFont.load_default()  # 使用默认字体

        def get_random_color():
            """生成随机颜色"""
            return "#{:06x}".format(random.randint(0, 0xFFFFFF))

        def draw_annotation(label, node: TreeElementNode):
            """绘制元素标注"""
            box = node.bounding_box  # 获取边界框
            color = get_random_color()  # 获取随机颜色

            # 缩放并填充边界框，同时裁剪边界框
            adjusted_box = (
                int(box.left * scale) + padding,  # 调整左边界
                int(box.top * scale) + padding,  # 调整上边界
                int(box.right * scale) + padding,  # 调整右边界
                int(box.bottom * scale) + padding  # 调整下边界
            )
            # 绘制边界框
            draw.rectangle(adjusted_box, outline=color, width=2)  # 绘制矩形边框

            # 标签尺寸
            label_width = draw.textlength(str(label), font=font)  # 计算标签宽度
            label_height = font_size  # 标签高度
            left, top, right, bottom = adjusted_box  # 解包边界框坐标

            # 标签位置在边界框上方
            label_x1 = right - label_width  # 标签左边界
            label_y1 = top - label_height - 4  # 标签上边界
            label_x2 = label_x1 + label_width  # 标签右边界
            label_y2 = label_y1 + label_height + 4  # 标签下边界

            # 绘制标签背景和文本
            draw.rectangle([(label_x1, label_y1), (label_x2, label_y2)], fill=color)  # 绘制标签背景
            draw.text((label_x1 + 2, label_y1 + 2), str(label), fill=(255, 255, 255), font=font)  # 绘制标签文本

        # 并行绘制标注
        with ThreadPoolExecutor() as executor:  # 使用线程池执行器
            executor.map(draw_annotation, range(len(nodes)), nodes)  # 并行绘制所有标注
        return padded_screenshot  # 返回带标注的截图
    
    def get_annotated_image_data(self)->tuple[Image.Image,list[TreeElementNode],list[ScrollElementNode]]:
        """获取带标注的图像数据"""
        node=GetRootControl()  # 获取根控件
        nodes,_,scroll_nodes=self.get_appwise_nodes(node=node)  # 获取应用级节点
        screenshot=self.annotated_screenshot(nodes=nodes,scale=1.0)  # 生成标注截图
        return screenshot,nodes,scroll_nodes  # 返回截图和节点数据