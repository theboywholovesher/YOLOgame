# -*- coding: utf-8 -*-
"""
道具类
"""
import pygame
from settings import *


class PowerUp:
    """
    道具类 - 可收集的增益道具
    """

    def __init__(self, x, y, powerup_type):
        """
        初始化道具
        """
        self.x = x
        self.y = y
        self.type = powerup_type
        self.width = 24
        self.height = 24
        self.vel_y = 0
        self.on_ground = False

        if powerup_type == 1:
            self.color = GREEN
        elif powerup_type == 2:
            self.color = CYAN
        else:
            self.color = YELLOW

    def update(self, platforms):
        """
        更新道具状态
        """
        if not self.on_ground:
            self.vel_y += GRAVITY

        self.y += self.vel_y

        for platform in platforms:
            if (self.x < platform.x + platform.width and
                    self.x + self.width > platform.x and
                    self.y < platform.y + platform.height and
                    self.y + self.height > platform.y):

                if self.vel_y > 0 and self.y < platform.y:
                    self.y = platform.y - self.height
                    self.vel_y = 0
                    self.on_ground = True

        if self.y + self.height >= SCREEN_HEIGHT - 50:
            self.y = SCREEN_HEIGHT - 50 - self.height
            self.vel_y = 0
            self.on_ground = True

    def draw(self, screen, screen_x=None, screen_y=None):
        """
        绘制道具及其图标

        参数:
            screen: pygame屏幕对象
            screen_x (int): 屏幕X坐标 (如果为None则使用对象的世界坐标)
            screen_y (int): 屏幕Y坐标 (如果为None则使用对象的世界坐标)
        """
        x = screen_x if screen_x is not None else self.x
        y = screen_y if screen_y is not None else self.y

        # 绘制道具主体
        pygame.draw.rect(screen, self.color, (x, y, self.width, self.height))

        # 绘制道具图标
        if self.type == 1:  # 生命恢复 - 十字符号
            pygame.draw.line(screen, WHITE, (x + 8, y + 12), (x + 16, y + 12), 2)
            pygame.draw.line(screen, WHITE, (x + 12, y + 8), (x + 12, y + 16), 2)
        elif self.type == 2:  # 武器升级 - 三角形
            pygame.draw.polygon(screen, WHITE, [
                (x + 12, y + 6),
                (x + 18, y + 18),
                (x + 6, y + 18)
            ])
        else:  # 分数奖励 - 圆圈
            pygame.draw.circle(screen, WHITE, (x + 12, y + 12), 6, 2)
