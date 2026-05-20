from ctypes import pythonapi
# settings.py
# 游戏全局配置，所有常量集中管理
import pygame
import os
# ===== 窗口设置 =====
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
CAPTION = "第七夜图书馆"

# ===== 颜色（RGB） =====
# 背景灰色
BG_COLOR = (200, 200, 200)
# 对话框白色
DIALOG_BG_COLOR = (255, 255, 255)
# 文字黑色
TEXT_COLOR = (0, 0, 0)
# 选项按钮背景色（浅灰色）
BUTTON_BG_COLOR = (240, 240, 240)
# 选项按钮边框色（深灰）
BUTTON_BORDER_COLOR = (100, 100, 100)
# 状态栏背景（半透明深色）
STATUS_BG_COLOR = (50, 50, 50, 180)

# ===== 字体设置 =====
# 字体文件路径（如果系统没有指定字体，pygame 会使用默认字体）
# 你可以把某个中文字体文件（如 simhei.ttf）放在 assets 文件夹下
FONT_PATH = None          # None 表示使用 pygame 默认字体
DIALOG_FONT_SIZE = 22     # 对话框文字大小
OPTION_FONT_SIZE = 20     # 选项按钮文字大小
STATUS_FONT_SIZE = 20     # 状态栏文字大小

# ===== 界面区域坐标 (x, y, width, height) =====

# 立绘占位区域（灰色矩形，日后可替换为图片）
PORTRAIT_RECT = pygame.Rect(540, 90, 160, 210)

# 对话框区域（剧情文本显示在这里）
DIALOG_RECT = pygame.Rect(50, 390, 700, 170)

# 选项区域（选项按钮从这里开始向下排列）
OPTION_START_Y = 450       # 第一个选项的 Y 坐标
OPTION_HEIGHT = 40         # 每个选项按钮的高度
OPTION_MARGIN = 10         # 选项之间的间距

# 状态栏区域（显示 san 值、per 值等）
STATUS_RECT = pygame.Rect(40, 30, 150, 60)

# ===== 逐字打印速度 =====
# 每个字符显示间隔（秒）
CHAR_DELAY = 0.1

# ===== 辅助函数：获取字体（会根据大小创建） =====
# 因为不同模块都需要字体，所以写成一个函数统一管理
_font_cache = {}

# settings.py 中关于字体的部分

# 字体设置
# 如果你有字体文件，可以设置 FONT_PATH = "assets/simhei.ttf"
# 否则设置为 None，让 pygame 使用默认字体（可能不支持中文）
FONT_PATH = "C:/Windows/Fonts/simhei.ttf"   # 或者指定一个存在的字体文件路径

def get_font(size):
    """获取指定大小的字体，优先使用系统黑体"""
    if FONT_PATH and os.path.exists(FONT_PATH):
        return pygame.font.Font(FONT_PATH, size)
    # 尝试加载系统黑体/微软雅黑（Windows）
    try:
        # pygame 2.0+ 支持直接传字体名称
        return pygame.font.SysFont("simhei", size)
    except:
        # 如果都失败，使用默认字体（可能无中文）
        return pygame.font.Font(None, size)

# 背景图片文件夹路径
BACKGROUNDS_DIR = os.path.join("backgrounds")
DEFAULT_BG_COLOR = (200, 200, 200)   # 当背景图加载失败时的后备颜色