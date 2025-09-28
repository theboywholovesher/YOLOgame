# -*- coding: utf-8 -*-
"""
子弹类
"""
import pygame
from settings import *


class Bullet:
    """
    子弹类 - 处理玩家和敌人的射击
    """

    def __init__(self, x, y, vel_x, vel_y, is_player_bullet, is_laser=False):
        """
        初始化子弹
        """
        self.x = x
        self.y = y
        self.vel_x = vel_x
        self.vel_y = vel_y
        self.is_player_bullet = is_player_bullet
        self.is_laser = is_laser

        self.width = 8 if not is_laser else 12
        self.height = 4 if not is_laser else 6
        self.damage = 1 if not is_laser else 2

    def update(self):
        """更新子弹位置"""
        self.x += self.vel_x
        self.y += self.vel_y

    def is_off_screen(self):
        """
        检查子弹是否离开屏幕 - 使用世界坐标系统
        """
        # 对于向上卷轴游戏，子弹应该能够超出屏幕范围
        # 只检查水平边界，垂直边界放宽

        return self.x < -50 or self.x > SCREEN_WIDTH + 50  # 大幅放宽垂直边界

    def draw(self, screen, screen_x=None, screen_y=None):
        """
        绘制子弹

        参数:
            screen: pygame屏幕对象
            screen_x (int): 屏幕X坐标 (如果为None则使用对象的世界坐标)
            screen_y (int): 屏幕Y坐标 (如果为None则使用对象的世界坐标)
        """
        x = screen_x if screen_x is not None else self.x
        y = screen_y if screen_y is not None else self.y

        # 根据子弹类型选择颜色
        if self.is_player_bullet:
            color = YELLOW if not self.is_laser else CYAN
        else:
            color = RED

        # 根据类型选择绘制方式
        if self.is_laser:
            pygame.draw.ellipse(screen, color, (x, y, self.width, self.height))
        else:
            pygame.draw.rect(screen, color, (x, y, self.width, self.height))