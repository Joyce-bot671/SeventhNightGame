# main.py
# 游戏主入口，初始化各模块并运行主循环

import pygame
import sys
from settings import *
from state import GameState
from story_engine import StoryEngine
from ui import UI

def main():
    # 初始化 pygame
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption(CAPTION)
    clock = pygame.time.Clock()

    # 创建游戏状态和剧情引擎
    game_state = GameState()
    story_engine = StoryEngine("story.json", game_state)  # 确保路径正确
    ui = UI(screen, story_engine)

    # 加载起始节点
    start_node = story_engine.get_current_node()
    ui.load_node(start_node)

    running = True
    while running:
        # 计算帧间隔时间（秒）
        dt = clock.tick(60) / 1000.0

        # 收集事件
        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                running = False

        # 更新 UI（内部会处理用户输入和剧情推进）
        # 如果 update 返回 True，表示发生了节点切换（可选，这里不强制使用返回值）
        ui.update(dt, events)

        # 绘制所有界面元素（传入 game_state 用于显示 san/per）
        ui.draw(game_state)

        # 刷新屏幕
        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()