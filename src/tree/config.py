# UI树模块配置文件
# 定义UI元素类型和操作相关的常量

# 交互式控件类型名称集合
INTERACTIVE_CONTROL_TYPE_NAMES=set([
    'ButtonControl',  # 按钮控件
    'ListItemControl',  # 列表项控件
    'MenuItemControl',  # 菜单项控件
    'DocumentControl',  # 文档控件
    'EditControl',  # 编辑控件
    'CheckBoxControl',  # 复选框控件
    'RadioButtonControl',  # 单选按钮控件
    'ComboBoxControl',  # 组合框控件
    'HyperlinkControl',  # 超链接控件
    'SplitButtonControl',  # 分割按钮控件
    'TabItemControl',  # 选项卡控件
    'TreeItemControl',  # 树项控件
    'DataItemControl',  # 数据项控件
    'HeaderItemControl',  # 标题项控件
    'TextBoxControl',  # 文本框控件
    'SpinnerControl',  # 微调控件
    'ScrollBarControl'  # 滚动条控件
])

# 默认操作集合
DEFAULT_ACTIONS=set([
    'Click',  # 点击
    'Press',  # 按下
    'Jump',  # 跳转
    'Check',  # 选中
    'Uncheck',  # 取消选中
    'Double Click'  # 双击
])

# 信息控件类型名称集合
INFORMATIVE_CONTROL_TYPE_NAMES=set([
    'TextControl',  # 文本控件
    'ImageControl'  # 图像控件
])

# 线程最大重试次数
THREAD_MAX_RETRIES = 3