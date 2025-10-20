# 桌面模块配置文件
# 定义桌面控制相关的常量和配置

from typing import Set

# 浏览器进程名称集合
BROWSER_NAMES=set(['msedge.exe','chrome.exe','firefox.exe'])

# 需要避免的应用程序类名集合
AVOIDED_APPS:Set[str]=set([
    'AgentUI'  # 代理UI应用
])

# 需要排除的应用程序类名集合
EXCLUDED_APPS:Set[str]=set([
    'Progman',  # 程序管理器
    'Shell_TrayWnd',  # 任务栏窗口
    'Shell_SecondaryTrayWnd',  # 辅助任务栏窗口
    'Microsoft.UI.Content.PopupWindowSiteBridge',  # Microsoft UI弹窗桥接
    'Windows.UI.Core.CoreWindow',  # Windows UI核心窗口
])

# 进程DPI感知级别 - 每监视器DPI感知
PROCESS_PER_MONITOR_DPI_AWARE = 2