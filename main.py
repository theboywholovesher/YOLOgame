# -*- coding: utf-8 -*-
"""
主程序入口
"""
import multiprocessing

import pygame
from game import Game
from actions import get_action


def main():
    """
    程序入口点
    """
    # 统一初始化pygame
    pygame.init()
    pygame.mixer.init()  # 显式初始化音频子系统
    # 启动骨骼检测进程，传递基础路径
    p = multiprocessing.Process(target=get_action, args=(data_queue,), daemon=True)
    p.start()

    # 创建游戏实例并运行
    game = Game(data_queue)
    game.run()


if __name__ == "__main__":
    multiprocessing.freeze_support()

    # 创建队列应在保护块内
    data_queue = multiprocessing.Queue(maxsize=2)

    main()