# -*- coding: utf-8 -*-
"""
玩家角色类 - 使用独立进程进行骨架可视化
"""
import math
import pygame
import time
from bullet import Bullet
from move_input import PoseActionDetector
from settings import *


# 移除独立的骨骼可视化窗口，改为在主窗口中显示骨骼检测信息


# 移除关键点提取函数，不再需要独立的骨骼可视化


class Player:
    """
    玩家角色类 - 集成骨骼检测功能
    """

    def __init__(self, x, y, data_queue):
        """
        初始化玩家角色
        """

        self.visualization_process = None
        self.data_queue = data_queue
        self.PoseActionDetector = PoseActionDetector(self.data_queue)
        self.FORWARD_RIGHT = 1
        self.target_angle = None
        self.move_direction = 1  # 1: 向右, -1: 向左
        self.last_jump_time = time.time()

        # ========== 姿态检测 ==========
        # 移除独立的骨骼可视化窗口，改为在主窗口中显示
        # 初始化动作状态
        self.act = {
            'action': 'unknown',
            'move': 'unknown',
            'jumping': False,
            'torso_angle': 0,
            'knee_angle': 0,
            'ankle_speed_y': 0
        }

        # ========== 位置和尺寸 ==========
        self.x = x
        self.y = y
        self.width = 32
        self.height = 48

        # ========== 运动属性 ==========
        self.vel_x = 0
        self.vel_y = 0
        self.speed = PLAYER_SPEED
        self.on_ground = False

        # ========== 游戏属性 ==========
        self.health = 100
        self.max_health = 100
        self.score = 0
        self.facing_right = True

        # ========== 战斗属性 ==========
        self.shoot_delay = 0
        self.invulnerable = 0
        self.weapon_type = 1  # 武器类型 (1:普通, 2:散弹, 3:激光)

        # ========== 瞄准系统 ==========
        self.aim_angle = 0
        self.aim_distance = 100

        # 初始化瞄准角度
        self.initialize_aim_angle()

        # 启动异步动作检测线程
        p = threading.Thread(target=self.get_action, daemon=True)
        p.start()

    def initialize_aim_angle(self):
        """
        根据角色面朝方向初始化瞄准角度
        """
        if self.facing_right:
            self.aim_angle = 0
        else:
            self.aim_angle = math.pi

    def get_action(self):
        """异步获取动作数据"""
        while True:
            try:
                if not self.data_queue.empty():
                    results, frame = self.data_queue.get()
                    if results is not None and frame is not None:
                        # 直接使用PoseActionDetector处理数据
                        self.act = self.PoseActionDetector.process_frame()
            except:
                pass
            time.sleep(0.01)  # 避免CPU占用过高

    def __del__(self):
        """析构函数"""
        pass

    def handle_right_click(self, mouse_pos, screen_x=None, screen_y=None):
        """
        处理鼠标右键点击，计算目标角度
        """
        # 获取玩家在屏幕上的实际位置
        player_screen_x = screen_x if screen_x is not None else self.x
        player_screen_y = screen_y if screen_y is not None else self.y

        # 计算玩家中心位置
        center_x = player_screen_x + self.width // 2
        center_y = player_screen_y + self.height // 2

        # 计算鼠标点击位置与玩家中心的差值
        dx = mouse_pos[0] - center_x
        dy = mouse_pos[1] - center_y

        # 计算目标角度（弧度）
        self.target_angle = math.atan2(dy, dx)

        # 立即更新角色朝向
        self.aim_angle = self.target_angle
        normalized_angle = self.aim_angle
        if normalized_angle > math.pi:
            normalized_angle -= math.pi * 2
        self.facing_right = abs(normalized_angle) < math.pi / 2

    def toggle_direction(self):
        """切换移动方向"""
        self.move_direction *= -1
        # 同时更新面朝方向
        self.facing_right = self.move_direction == 1
        # 同步更新瞄准角度
        self.initialize_aim_angle()

    def get_shoot_position(self):
        """获取当前发射位置（世界坐标）"""
        return (
            self.x + self.width // 2,
            self.y + self.height // 3  # 与shoot方法中保持一致的发射点
        )

    def update(self, platforms):
        """
        更新玩家状态 - 每帧调用
        """
        # ========== 处理姿态输入 ==========
        self.vel_x = 0
        if self.act["move"] == "walking":
            self.vel_x = self.speed * self.move_direction * 1
        elif self.act["move"] == "running":
            self.vel_x = self.speed * self.move_direction * 1.3

        # 跳跃控制
        if self.act['jumping'] and time.time() - self.last_jump_time > 1:
            self.last_jump_time = time.time()
            if self.act['ankle_speed_y'] > 40:
                self.vel_y = JUMP_STRENGTH * 1.3
            else:
                self.vel_y = JUMP_STRENGTH

        # ========== 处理键盘输入 ==========
        keys = pygame.key.get_pressed()

        # 水平移动控制
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.vel_x = -self.speed * self.FORWARD_RIGHT
            self.facing_right = False
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.vel_x = self.speed * self.FORWARD_RIGHT
            self.facing_right = True

        # 跳跃控制
        if (keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_w]) and self.on_ground:
            self.vel_y = JUMP_STRENGTH
            self.on_ground = False

        # ========== 物理系统 ==========
        if not self.on_ground:
            self.vel_y += GRAVITY

        # 更新位置
        self.x += self.vel_x
        self.y += self.vel_y
        if self.y > 600:
            self.y = 500
            self.x = 100
        # 屏幕边界限制
        if self.x < 0:
            self.x = 0
            self.vel_x = 0  # 碰撞后停止移动
        elif self.x > SCREEN_WIDTH - self.width-10:
            self.x = SCREEN_WIDTH - self.width-10
            self.vel_x = 0  # 碰撞后停止移动

        # ========== 碰撞检测 ==========
        self.on_ground = False
        self.check_platform_collision(platforms)

        # ========== 更新计时器 ==========
        if self.shoot_delay > 0:
            self.shoot_delay -= 1
        if self.invulnerable > 0:
            self.invulnerable -= 1

        if self.target_angle is not None:
            # 计算当前角度与目标角度的差值
            angle_diff = self.target_angle - self.aim_angle

            # 处理角度环绕（取最短路径）
            if angle_diff > math.pi:
                angle_diff -= 2 * math.pi
            elif angle_diff < -math.pi:
                angle_diff += 2 * math.pi

            # 逐渐转向目标角度
            turn_speed = 0.1  # 转向速度
            if abs(angle_diff) > turn_speed:
                self.aim_angle += turn_speed * (1 if angle_diff > 0 else -1)
            else:
                self.aim_angle = self.target_angle
                self.target_angle = None  # 到达目标角度后清除

            # 确保角度在0到2π范围内
            self.aim_angle %= (2 * math.pi)

            # 更新面朝方向
            normalized_angle = self.aim_angle
            if normalized_angle > math.pi:
                normalized_angle -= math.pi * 2
            self.facing_right = abs(normalized_angle) < math.pi / 2

    def handle_mouse_wheel(self, wheel_y):
        """
        处理鼠标滚轮输入来调整瞄准角度
        """
        angle_adjustment = -wheel_y * AIM_SENSITIVITY
        self.aim_angle += angle_adjustment

        # 保持角度在 0 到 2π 范围内
        while self.aim_angle > math.pi * 2:
            self.aim_angle -= math.pi * 2
        while self.aim_angle < 0:
            self.aim_angle += math.pi * 2

        # 根据瞄准角度更新角色面朝方向
        normalized_angle = self.aim_angle
        if normalized_angle > math.pi:
            normalized_angle = normalized_angle - math.pi * 2

        self.facing_right = abs(normalized_angle) < math.pi / 2

    def check_platform_collision(self, platforms):
        """
        检查与平台的碰撞

        参数:
            platforms (list): 平台对象列表
        """
        # 重置地面状态，然后检查碰撞
        self.on_ground = False

        for platform in platforms:
            if platform.is_ground:
                # 地面平台特殊处理：检查玩家是否在屏幕底部区域
                screen_bottom = SCREEN_HEIGHT - PLATFORM_HEIGHT
                if (self.x < platform.width and  # 水平重叠
                        self.x + self.width > 0 and
                        self.y + self.height >= screen_bottom and  # 玩家底部接触或超过屏幕底部
                        self.vel_y >= 0):  # 玩家正在下落
                    self.y = screen_bottom - self.height
                    self.vel_y = 0
                    self.on_ground = True
            else:
                # 普通平台使用世界坐标进行碰撞检测
                platform_x = platform.x
                platform_y = platform.y
                platform_width = platform.width
                platform_height = platform.height

                # 检查是否有碰撞
                if (self.x < platform_x + platform_width and
                        self.x + self.width > platform_x and
                        self.y < platform_y + platform_height and
                        self.y + self.height > platform_y):

                    # 从上方落到平台上
                    if self.vel_y > 0 and self.y < platform_y:
                        self.y = platform_y - self.height
                        self.vel_y = 0
                        self.on_ground = True
                    # 从下方撞到平台
                    elif self.vel_y < 0 and self.y + self.height > platform_y + platform_height:
                        self.y = platform_y + platform_height
                        self.vel_y = 0
                    # 侧面碰撞
                    else:
                        if self.vel_x > 0:
                            self.x = platform_x - self.width
                        else:
                            self.x = platform_x + platform_width

        # 屏幕边界限制
        if self.x < 0:
            self.x = 0
        elif self.x + self.width > SCREEN_WIDTH:
            self.x = SCREEN_WIDTH - self.width

    def shoot(self, bullets):
        """
        玩家射击功能
        """
        if self.shoot_delay <= 0:
            # 使用与瞄准线相同的发射位置计算
            shoot_x, shoot_y = self.get_shoot_position()

            vel_x = math.cos(self.aim_angle) * BULLET_SPEED
            vel_y = math.sin(self.aim_angle) * BULLET_SPEED

            if self.weapon_type == 1:  # 普通射击
                bullets.append(Bullet(shoot_x, shoot_y, vel_x, vel_y, True))
                self.shoot_delay = 8

            elif self.weapon_type == 2:  # 散弹射击
                bullets.append(Bullet(shoot_x, shoot_y, vel_x, vel_y, True))

                spread_angle = 0.3
                vel_x1 = math.cos(self.aim_angle - spread_angle) * BULLET_SPEED * 0.8
                vel_y1 = math.sin(self.aim_angle - spread_angle) * BULLET_SPEED * 0.8
                bullets.append(Bullet(shoot_x, shoot_y, vel_x1, vel_y1, True))

                vel_x2 = math.cos(self.aim_angle + spread_angle) * BULLET_SPEED * 0.8
                vel_y2 = math.sin(self.aim_angle + spread_angle) * BULLET_SPEED * 0.8
                bullets.append(Bullet(shoot_x, shoot_y, vel_x2, vel_y2, True))

                self.shoot_delay = 12

            elif self.weapon_type == 3:  # 激光射击
                bullets.append(Bullet(shoot_x, shoot_y, vel_x * 1.5, vel_y * 1.5, True, True))
                self.shoot_delay = 6

    def take_damage(self, damage):
        """
        玩家受伤处理
        """
        if self.invulnerable <= 0:
            self.health -= damage
            self.invulnerable = 60
            return True
        return False

    def draw(self, screen, screen_x=None, screen_y=None):
        """
        绘制玩家角色

        参数:
            screen: pygame屏幕对象
            screen_x (int): 屏幕X坐标 (如果为None则使用对象的世界坐标)
            screen_y (int): 屏幕Y坐标 (如果为None则使用对象的世界坐标)
        """
        x = screen_x if screen_x is not None else self.x
        y = screen_y if screen_y is not None else self.y

        # 无敌时间内闪烁效果
        if self.invulnerable > 0 and self.invulnerable % 10 < 5:
            return

        # 绘制人形角色
        self.draw_human_figure(screen, BLUE, self.facing_right, x, y)

    def draw_human_figure(self, screen, color, facing_right, x, y):
        """绘制简单的人形图形"""
        # 应用缩放
        from settings import SCALE_X, SCALE_Y
        
        # ========== 头部 ==========
        head_radius = int(6 * SCALE_X)
        head_x = x + int(self.width // 2 * SCALE_X)
        head_y = y + int((head_radius + 2) * SCALE_Y)
        pygame.draw.circle(screen, color, (head_x, head_y), head_radius)

        # ========== 身体 ==========
        body_width = int(12 * SCALE_X)
        body_height = int(20 * SCALE_Y)
        body_x = x + int((self.width - body_width) // 2 * SCALE_X)
        body_y = head_y + int(head_radius * SCALE_Y)
        pygame.draw.rect(screen, color, (body_x, body_y, body_width, body_height))

        # ========== 手臂 ==========
        arm_length = int(12 * SCALE_X)
        arm_y = body_y + int(5 * SCALE_Y)

        # 武器手臂（根据瞄准角度）
        weapon_arm_end_x = body_x + body_width // 2 + int(math.cos(self.aim_angle) * arm_length)
        weapon_arm_end_y = arm_y + int(math.sin(self.aim_angle) * arm_length)

        pygame.draw.line(screen, color,
                         (body_x + body_width // 2, arm_y),
                         (weapon_arm_end_x, weapon_arm_end_y), int(3 * SCALE_X))

        # 另一只手臂
        if facing_right:
            pygame.draw.line(screen, color, (body_x, arm_y),
                             (body_x - arm_length // 2, arm_y + int(3 * SCALE_Y)), int(3 * SCALE_X))
        else:
            pygame.draw.line(screen, color, (body_x + body_width, arm_y),
                             (body_x + body_width + arm_length // 2, arm_y + int(3 * SCALE_Y)), int(3 * SCALE_X))

        # ========== 武器 ==========
        weapon_size = int(8 * SCALE_X)
        weapon_x = weapon_arm_end_x - weapon_size // 2
        weapon_y = weapon_arm_end_y - int(2 * SCALE_Y)
        pygame.draw.rect(screen, GRAY, (weapon_x, weapon_y, weapon_size, int(4 * SCALE_Y)))

        # ========== 腿部 ==========
        leg_length = int(15 * SCALE_Y)
        leg_y = body_y + body_height
        leg_bottom_y = leg_y + leg_length

        pygame.draw.line(screen, color, (body_x + int(3 * SCALE_X), leg_y),
                         (body_x + int(1 * SCALE_X), leg_bottom_y), int(3 * SCALE_X))
        pygame.draw.line(screen, color, (body_x + body_width - int(3 * SCALE_X), leg_y),
                         (body_x + body_width - int(1 * SCALE_X), leg_bottom_y), int(3 * SCALE_X))

    def stop(self):
        """停止所有资源"""
        if self.visualization_process.is_alive():
            self.visualization_process.terminate()
            self.visualization_process.join()
