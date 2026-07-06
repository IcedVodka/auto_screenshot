"""Application-wide constants and localized labels."""

import os

APP_NAME = "AutoScreenshot"

CONFIG_DIR = os.path.join(os.getenv("APPDATA") or os.path.expanduser("~"), APP_NAME)
CONFIG_PATH = os.path.join(CONFIG_DIR, "settings.json")

# UI labels (Simplified Chinese)
L_OUTPUT_PATH = "输出路径"
L_OPEN_FOLDER = "打开文件夹"
L_NAME_FORMAT = "文件名格式"
L_INTERVAL = "截图间隔 (时:分:秒)"
L_CAPTURE_SCOPE = "截图范围"
L_SCOPE_PRIMARY = "主屏"
L_SCOPE_ALL = "所有屏幕"
L_FORMAT = "格式"
L_QUALITY = "质量"
L_GRAY = "灰度"
L_STOP_IDLE = "离开时停止截图"
L_IDLE_THRESHOLD = "用户离开空闲阈值(分钟)"
L_MINUTES = "分钟"
L_AUTO_START = "程序启动时开始自动截图"
L_START_MIN = "程序启动时最小化至任务栏"
L_STARTUP = "开机启动"
L_MINIMIZE_TRAY = "关闭窗口时最小化到托盘"
L_SKIP_SIMILAR = "跳过相似截图"
L_MATCH = "匹配"
L_CAPTURE_NOW = "立即截图"
L_AUTO_CAPTURE = "自动截图"
L_START = "开始"
L_STOP = "停止"
L_STATUS_READY = "就绪"
L_STATUS_RUNNING = "正在运行"
L_STATUS_STOPPED = "已停止"
L_STATUS_SKIPPED = "已跳过"
L_STATUS_SAVED = "已保存"
L_HELP_TITLE = "格式帮助"
L_HELP_TEXT = (
    "占位符:\n"
    "%Y=年 %M=月 %D=日 %H=时 %N=分 %S=秒\n"
    "用 \\ 或 / 创建子文件夹\n"
    "例如: %Y\\%Y%M\\%Y-%M-%D\\%Y-%M-%D %H-%N-%S-xxx"
)
