# ui.py
# 游戏界面：每句独立显示，按 Enter 显示下一句，清空之前内容

import pygame
import re
import os
import settings

class SentencePrinter:
    """将段落分割成句子，每次按 Enter 显示下一句，清空旧内容"""
    def __init__(self, font, rect):
        self.font = font
        self.rect = rect
        self.sentences = []          # 句子列表
        self.current_index = 0       # 下一个要显示的句子索引（0 表示未显示任何句子）
        self.current_sentence = ""   # 当前正在显示的句子
        self.finished = False         # 整个段落是否已结束

    def set_text(self, text):
        """设置段落文本，并分割成句子"""
        # 按 。 ！ ？ \n 分割，保留分隔符
        parts = re.split(r'([\n])', text)
        self.sentences = []
        current = ""
        for part in parts:
            if part in "\n":
                current += part
                if current.strip():
                    self.sentences.append(current)
                current = ""
            else:
                current += part
        if current.strip():
            self.sentences.append(current)
        # 如果分割失败，整个作为一个句子
        if not self.sentences:
            self.sentences = [text]

        self.current_index = 0
        self.finished = False
        # 自动显示第一句
        self._show_next_sentence()

    def _show_next_sentence(self):
        """内部方法：显示下一句，清空当前句子"""
        if self.current_index < len(self.sentences):
            self.current_sentence = self.sentences[self.current_index]
            self.current_index += 1
        else:
            self.current_sentence = ""
            self.finished = True

    def advance(self):
        """按 Enter 时调用，显示下一句（清空旧内容）"""
        if self.finished:
            return False
        self._show_next_sentence()
        return True

    def is_finished(self):
        """整个段落是否已显示完毕"""
        return self.finished

    def get_display_text(self):
        """返回当前正在显示的句子（不累积）"""
        return self.current_sentence

    def draw(self, screen):
        """绘制当前句子，自动换行"""
        if not self.current_sentence:
            return

        # 自动换行
        words = list(self.current_sentence)  # 按字符拆分
        lines = []
        current_line = ""
        for ch in words:
            test_line = current_line + ch
            test_surface = self.font.render(test_line, True, settings.TEXT_COLOR)
            if test_surface.get_width() <= self.rect.width - 20:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                current_line = ch
        if current_line:
            lines.append(current_line)

        y_offset = self.rect.y + 10
        line_height = self.font.get_height()
        for line in lines:
            text_surface = self.font.render(line, True, settings.TEXT_COLOR)
            screen.blit(text_surface, (self.rect.x + 10, y_offset))
            y_offset += line_height
            if y_offset > self.rect.y + self.rect.height - 10:
                break


class UI:
    def __init__(self, screen, story_engine):
        self.screen = screen
        self.engine = story_engine

        # 创建字体（优先中文字体）
        self.dialog_font = self._get_chinese_font(settings.DIALOG_FONT_SIZE)
        self.option_font = self._get_chinese_font(settings.OPTION_FONT_SIZE)
        self.status_font = self._get_chinese_font(settings.STATUS_FONT_SIZE)

        self.printer = SentencePrinter(self.dialog_font, settings.DIALOG_RECT)

        self.options = []          # 选项按钮 (surface, rect, index)
        self.current_node_type = None
        self.waiting_for_enter = False   # 段落结束后等待回车推进剧情
        self.backgrounds = {}  # 缓存已加载的背景图 {bg_id: Surface}
        self.current_bg = None  # 当前背景 Surface
        self.current_bg_id = None  # 当前背景 ID

    def load_background(self, bg_id):
        """加载指定 ID 的背景图片，如果已缓存则直接使用"""
        if not bg_id:
            return
        if bg_id == self.current_bg_id:
            return  # 背景相同，无需切换

        # 检查缓存
        if bg_id in self.backgrounds:
            self.current_bg = self.backgrounds[bg_id]
            self.current_bg_id = bg_id
            return

        # 构造文件路径
        file_path = os.path.join(settings.BACKGROUNDS_DIR, f"{bg_id}.jpg")

        # 支持多种扩展名（含大小写）
        extensions = ['.jpg', '.JPG', '.png', '.PNG', '.jpeg', '.JPEG', '.bmp', '.BMP']
        loaded = False
        for ext in extensions:
            file_path = os.path.join(settings.BACKGROUNDS_DIR, f"{bg_id}{ext}")
            if os.path.exists(file_path):
                try:
                    img = pygame.image.load(file_path)
                    img = pygame.transform.scale(img, (settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT))
                    self.backgrounds[bg_id] = img
                    self.current_bg = img
                    self.current_bg_id = bg_id
                    print(f"成功加载背景: {file_path}")  # 可选调试
                    loaded = True
                    break
                except pygame.error as e:
                    print(f"加载失败 {file_path}: {e}")
        if not loaded:
            print(f"未找到背景图片: {bg_id} 在 {settings.BACKGROUNDS_DIR} 中")
            self.current_bg = None

    def load_node(self, node):
        """根据剧情节点刷新界面（背景、文本、选项）"""
        if node is None:
            self.current_node_type = "end"
            return

        # 切换背景（如果节点指定了 background）
        if "background" in node:
            self.load_background(node["background"])

    def _get_chinese_font(self, size):
        """加载中文字体（优先使用 settings.FONT_PATH 指定的文件）"""
        import os
        if hasattr(settings, 'FONT_PATH') and settings.FONT_PATH:
            if os.path.exists(settings.FONT_PATH):
                return pygame.font.Font(settings.FONT_PATH, size)
        # 系统字体后备
        font_names = ["SimHei", "Microsoft YaHei", "PingFang SC", "NotoSansCJK-Regular"]
        for name in font_names:
            try:
                font = pygame.font.SysFont(name, size)
                test_surf = font.render("中", True, (0,0,0))
                if test_surf.get_width() > 0:
                    return font
            except:
                continue
        return pygame.font.Font(None, size)

    def load_node(self, node):
        """根据剧情节点刷新界面"""
        if node is None:
            self.current_node_type = "end"
            return
        self.current_node_type = node["type"]
        if node["type"] == "paragraph":
            self.printer.set_text(node["content"])
            self.options = []
            self.waiting_for_enter = False
        elif node["type"] == "choice":
            self.printer.set_text("")   # 清空对话框
            self._build_options(node["options"])
            self.waiting_for_enter = False

    def _build_options(self, options_list):
        self.options = []
        y = settings.OPTION_START_Y
        for idx, opt in enumerate(options_list):
            text = opt["text"]
            text_surf = self.option_font.render(text, True, settings.TEXT_COLOR)
            padding = 20
            button_width = text_surf.get_width() + padding * 2
            button_height = settings.OPTION_HEIGHT
            rect = pygame.Rect(settings.DIALOG_RECT.x, y, button_width, button_height)
            button_surf = pygame.Surface((button_width, button_height))
            button_surf.fill(settings.BUTTON_BG_COLOR)
            pygame.draw.rect(button_surf, settings.BUTTON_BORDER_COLOR, button_surf.get_rect(), 2)
            text_x = padding
            text_y = (button_height - text_surf.get_height()) // 2
            button_surf.blit(text_surf, (text_x, text_y))
            self.options.append((button_surf, rect, idx))
            y += button_height + settings.OPTION_MARGIN

    def update(self, dt, events):
        # 段落模式：检查是否需要等待回车推进剧情
        if self.current_node_type == "paragraph":
            if self.printer.is_finished():
                self.waiting_for_enter = True

        # 处理事件
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:   # 回车键
                    if self.current_node_type == "paragraph":
                        if not self.printer.is_finished():
                            # 显示下一句（自动清空旧内容）
                            self.printer.advance()
                        elif self.waiting_for_enter:
                            # 段落已结束，推进剧情
                            self.waiting_for_enter = False
                            next_node = self.engine.advance_paragraph()
                            self.load_node(next_node)
                            return True
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.current_node_type == "choice":
                    for surf, rect, idx in self.options:
                        if rect.collidepoint(event.pos):
                            next_node = self.engine.choose_option(idx)
                            self.load_node(next_node)
                            return True
        return False

    def draw(self, game_state):
        # 绘制背景（如果有）
        if self.current_bg:
            self.screen.blit(self.current_bg, (0, 0))
        else:
            # 后备：填充灰色背景
            self.screen.fill(settings.BG_COLOR)

        # 立绘占位
        pygame.draw.rect(self.screen, (150, 150, 150), settings.PORTRAIT_RECT)
        pygame.draw.rect(self.screen, (100, 100, 100), settings.PORTRAIT_RECT, 2)

        # 对话框背景
        pygame.draw.rect(self.screen, settings.DIALOG_BG_COLOR, settings.DIALOG_RECT)
        pygame.draw.rect(self.screen, settings.BUTTON_BORDER_COLOR, settings.DIALOG_RECT, 2)

        # 绘制当前句子
        self.printer.draw(self.screen)

        # 绘制选项按钮
        for surf, rect, _ in self.options:
            self.screen.blit(surf, rect)

        # 状态栏
        self._draw_status_bar(game_state)

    def _draw_status_bar(self, game_state):
        status_surf = pygame.Surface((settings.STATUS_RECT.width, settings.STATUS_RECT.height), pygame.SRCALPHA)
        status_surf.fill(settings.STATUS_BG_COLOR)
        self.screen.blit(status_surf, settings.STATUS_RECT)

        san_text = f"San: {game_state.san}"
        per_text = f"Per: {game_state.per}"
        san_surf = self.status_font.render(san_text, True, (255, 255, 255))
        per_surf = self.status_font.render(per_text, True, (255, 255, 255))
        self.screen.blit(san_surf, (settings.STATUS_RECT.x + 10, settings.STATUS_RECT.y + 5))
        self.screen.blit(per_surf, (settings.STATUS_RECT.x + 10, settings.STATUS_RECT.y + 30))