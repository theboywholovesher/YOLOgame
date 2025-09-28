# -*- coding: utf-8 -*-
"""
粒子效果类
"""
import random
import pygame


class Particle:
    """
    粒子效果类 - 用于爆炸和特效
    """

    def __init__(self, x, y, color, vel_x=None, vel_y=None):
        """
        初始化粒子
        """
        self.x = x
        self.y = y
        self.color = color
        self.vel_x = vel_x if vel_x else random.uniform(-3, 3)
        self.vel_y = vel_y if vel_y else random.uniform(-5, -1)
        self.life = 30
        self.max_life = 30
        self.size = random.randint(2, 4)

    def update(self):
        """更新粒子状态"""
        self.x += self.vel_x
        self.y += self.vel_y
        self.vel_y += 0.2
        self.life -= 1

    def draw(self, screen, screen_x=None, screen_y=None):
        """
        绘制粒子 - 带有渐变效果

        参数:
            screen: pygame屏幕对象
            screen_x (int): 屏幕X坐标 (如果为None则使用对象的世界坐标)
            screen_y (int): 屏幕Y坐标 (如果为None则使用对象的世界坐标)
        """
        x = screen_x if screen_x is not None else self.x
        y = screen_y if screen_y is not None else self.y

        if self.life > 0:
            # 计算透明度 (生命周期越短越透明)
            alpha = self.life / self.max_life
            current_size = int(self.size * alpha)
            if current_size > 0:
                pygame.draw.circle(screen, self.color, (int(x), int(y)), current_size)
