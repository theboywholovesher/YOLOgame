# -*- coding: utf-8 -*-
"""
敌人类
"""
import math
import pygame
from settings import *
from bullet import Bullet


class Enemy:
    """
    敌人类 - 具有AI行为的敌对角色
    """

    def __init__(self, x, y, platforms, enemy_type=1):
        """
        初始化敌人
        """
        self.platforms = platforms
        self.x = x
        self.y = y
        self.type = enemy_type

        self.vel_x = 0
        self.vel_y = 0
        self.speed = ENEMY_SPEED
        self.on_ground = False
        self.shoot_delay = 0
        self.direction = -1

        if enemy_type == 1:
            self.width = 24
            self.height = 32
            self.health = 1
            self.color = RED
            self.score_value = 100

        elif enemy_type == 2:
            self.width = 32
            self.height = 40
            self.health = 3
            self.color = ORANGE
            self.score_value = 300

        else:
            self.width = 64
            self.height = 80
            self.health = 20
            self.color = (128, 0, 128)
            self.score_value = 1000
            self.speed = ENEMY_SPEED * 0.5

    def update(self,platforms, player):
        """
        更新敌人状态
        """
        if not self.on_ground:
            self.vel_y += GRAVITY

        if abs(self.x - player.x) > 50:
            if self.x > player.x:
                self.vel_x = -self.speed
                self.direction = -1
            else:
                self.vel_x = self.speed
                self.direction = 1
        else:
            self.vel_x = 0

        self.x += self.vel_x
        self.y += self.vel_y

        self.on_ground = False
        self.check_platform_collision()

        if self.y + self.height >= SCREEN_HEIGHT - 50:
            self.y = SCREEN_HEIGHT - 50 - self.height
            self.vel_y = 0
            self.on_ground = True

        if self.x < -50:
            self.x = SCREEN_WIDTH+ 50
        elif self.x > SCREEN_WIDTH + 50:
            self.x = -50

        if self.shoot_delay > 0:
            self.shoot_delay -= 1

    def check_platform_collision(self):

        """
        敌人的平台碰撞检测
        """
        standing_on_platform = None
        for platform in self.platforms:
            if (self.x + self.width > platform.x and
                    self.x < platform.x + platform.width and
                    abs(self.y + self.height - platform.y) < 5 and
                    self.vel_y >= 0 ):
                standing_on_platform = platform
                break

        if standing_on_platform:
            if self.x < standing_on_platform.x:
                self.x = standing_on_platform.x
                self.vel_x = 0
            elif self.x + self.width > standing_on_platform.x + standing_on_platform.width:
                self.x = standing_on_platform.x + standing_on_platform.width - self.width
                self.vel_x = 0

        for platform in self.platforms:
            if (self.x < platform.x + platform.width and
                    self.x + self.width > platform.x and
                    self.y < platform.y + platform.height and
                    self.y + self.height > platform.y):

                if self.vel_y > 0 and self.y < platform.y:
                    self.y = platform.y - self.height
                    self.vel_y = 0
                    self.on_ground = True
                elif self.vel_y < 0 and self.y + self.height > platform.y + platform.height:
                    self.y = platform.y + platform.height
                    self.vel_y = 0
                else:
                    if self.vel_x > 0:
                        self.x = platform.x - self.width
                        self.vel_x = 0
                    else:
                        self.x = platform.x + platform.width
                        self.vel_x = 0

    def shoot(self, bullets, player):
        """
        敌人射击
        """
        if self.shoot_delay <= 0 and abs(self.x - player.x) < 300:
            bullet_x = self.x + self.width // 2
            bullet_y = self.y + self.height // 2

            dx = player.x - self.x
            dy = player.y - self.y
            distance = math.sqrt(dx * dx + dy * dy)

            if distance > 0:
                vel_x = (dx / distance) * BULLET_SPEED * 0.7
                vel_y = (dy / distance) * BULLET_SPEED * 0.7
                bullets.append(Bullet(bullet_x, bullet_y, vel_x, vel_y, False))

                if self.type == 1:
                    self.shoot_delay = 90
                elif self.type == 2:
                    self.shoot_delay = 60
                else:
                    self.shoot_delay = 30

    def take_damage(self, damage):
        """
        敌人受伤处理
        """
        self.health -= damage
        return self.health <= 0

    def draw(self, screen, screen_x=None, screen_y=None):
        """
        绘制敌人

        参数:
            screen: pygame屏幕对象
            screen_x (int): 屏幕X坐标 (如果为None则使用对象的世界坐标)
            screen_y (int): 屏幕Y坐标 (如果为None则使用对象的世界坐标)
        """
        x = screen_x if screen_x is not None else self.x
        y = screen_y if screen_y is not None else self.y

        facing_right = self.direction == 1
        self.draw_human_figure(screen, self.color, facing_right, x, y)

    def draw_human_figure(self, screen, color, facing_right, x, y):
        """
        绘制敌人的人形图形 - 根据类型调整大小

        参数:
            screen: pygame屏幕对象
            color: 敌人颜色
            facing_right (bool): 是否面朝右边
            x (int): 屏幕X坐标
            y (int): 屏幕Y坐标
        """
        # 根据敌人类型调整尺寸
        size_multiplier = 1.0
        if self.type == 2:  # 重装士兵
            size_multiplier = 1.2
        elif self.type == 3:  # Boss
            size_multiplier = 1.8

        # ========== 头部 ==========
        head_radius = int(6 * size_multiplier)
        head_x = x + self.width // 2
        head_y = y + head_radius + 2
        pygame.draw.circle(screen, color, (head_x, head_y), head_radius)

        # ========== 身体 ==========
        body_width = int(12 * size_multiplier)
        body_height = int(20 * size_multiplier)
        body_x = x + (self.width - body_width) // 2
        body_y = head_y + head_radius
        pygame.draw.rect(screen, color, (body_x, body_y, body_width, body_height))

        # ========== 手臂 ==========
        arm_length = int(12 * size_multiplier)
        arm_y = body_y + int(5 * size_multiplier)

        if facing_right:
            # 右臂 (武器臂)
            pygame.draw.line(screen, color, (body_x + body_width, arm_y),
                             (body_x + body_width + arm_length, arm_y), int(3 * size_multiplier))
            # 左臂
            pygame.draw.line(screen, color, (body_x, arm_y),
                             (body_x - arm_length // 2, arm_y + 3), int(3 * size_multiplier))
            # 武器
            weapon_width = int(8 * size_multiplier)
            weapon_height = int(4 * size_multiplier)
            pygame.draw.rect(screen, GRAY, (body_x + body_width + arm_length - 2,
                                            arm_y - weapon_height // 2, weapon_width, weapon_height))
        else:
            # 左臂 (武器臂)
            pygame.draw.line(screen, color, (body_x, arm_y),
                             (body_x - arm_length, arm_y), int(3 * size_multiplier))
            # 右臂
            pygame.draw.line(screen, color, (body_x + body_width, arm_y),
                             (body_x + body_width + arm_length // 2, arm_y + 3), int(3 * size_multiplier))
            # 武器
            weapon_width = int(8 * size_multiplier)
            weapon_height = int(4 * size_multiplier)
            pygame.draw.rect(screen, GRAY, (body_x - arm_length - weapon_width + 2,
                                            arm_y - weapon_height // 2, weapon_width, weapon_height))

        # ========== 腿部 ==========
        leg_length = int(15 * size_multiplier)
        leg_y = body_y + body_height
        leg_bottom_y = leg_y + leg_length

        # 左腿
        pygame.draw.line(screen, color, (body_x + int(3 * size_multiplier), leg_y),
                         (body_x + int(1 * size_multiplier), leg_bottom_y), int(3 * size_multiplier))
        # 右腿
        pygame.draw.line(screen, color, (body_x + body_width - int(1 * size_multiplier), leg_y),
                         (body_x + body_width - int(1 * size_multiplier), leg_bottom_y), int(3 * size_multiplier))
