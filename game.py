# -*- coding: utf-8 -*-
"""
游戏主类
"""
import threading
import pygame
import random
import player
from settings import *
from player import Player
from enemy import Enemy
from game_platform import PlatformManager, Platform
from powerup import PowerUp
from particle import Particle
from move_input import PoseActionDetector


class Game:
    """
    游戏主类 - 管理整个游戏的状态和逻辑
    """

    def __init__(self,data_queue):
        """初始化游戏"""

        self.running = False
        self.action = "standing"
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("朴同志大冒险 - 骨骼检测版")
        self.clock = pygame.time.Clock()
        self.data_queue = data_queue
        self.current_frame = None
        self.current_pose_results = None
        self.pose_detector = PoseActionDetector(data_queue)
        self.act = {
            'action': 'unknown',
            'move': 'unknown',
            'jumping': False,
            'torso_angle': 0,
            'knee_angle': 0,
            'ankle_speed_y': 0
        }
        self.bullets = []
        pygame.display.set_caption("朴同志大冒险")

        self.enemy_bullets = []
        self.enemies = []
        # 平台生成相关变量
        self.platform_manager = PlatformManager()
        self.platforms = self.platform_manager.platforms  # 引用 PlatformManager 的平台列表
        self.viewport_y = 0  # 垂直视口位置

        self.powerups = []
        self.particles = []

        self.game_state = "menu"
        self.enemy_spawn_timer = 0
        self.powerup_spawn_timer = 0
        self.level = 1
        self.enemies_killed = 0
        # 确保地面平台存在后再初始化玩家
        if not self.platform_manager.ground_platform:
            ground_y = SCREEN_HEIGHT - 100
            self.platform_manager.ground_platform = Platform(0, ground_y, SCREEN_WIDTH, PLATFORM_HEIGHT, is_ground=True)
            self.platform_manager.platforms.append(self.platform_manager.ground_platform)

        # 玩家站在地面平台上方
        var = self.platform_manager.ground_platform.y
        self.player = Player(100, 500,data_queue)  # 玩家站在地面平台上方100像素
        self.create_level()
        # 添加世界边界设置
        self.world_bounds = None

        # 初始化中文字体，解决乱码问题
        try:
            # 尝试使用系统中文字体
            self.font_large = pygame.font.SysFont('simhei', 48)  # 黑体
            self.font_medium = pygame.font.SysFont('simhei', 32)
            self.font_small = pygame.font.SysFont('simhei', 24)
        except:
            try:
                # 备选字体
                self.font_large = pygame.font.SysFont('microsoftyahei', 48)  # 微软雅黑
                self.font_medium = pygame.font.SysFont('microsoftyahei', 32)
                self.font_small = pygame.font.SysFont('microsoftyahei', 24)
            except:
                try:
                    # 最后备选
                    self.font_large = pygame.font.SysFont('arial', 48)
                    self.font_medium = pygame.font.SysFont('arial', 32)
                    self.font_small = pygame.font.SysFont('arial', 24)
                except:
                    # 默认字体
                    self.font_large = pygame.font.Font(None, 48)
                    self.font_medium = pygame.font.Font(None, 32)
                    self.font_small = pygame.font.Font(None, 24)
        
        # 启动背景音乐
        music_file = "videos/哈基米音乐-不在曼波_爱给网_aigei_com.mp3"
        threading.Thread(target=self.play_video, args=(music_file,), daemon=True).start()

    def play_video(self,music_file):
        pygame.mixer.music.load(music_file)
        pygame.mixer.music.play(-1)
        pygame.mixer.music.set_volume(0.5)

    def update_skeleton_data(self):
        """更新骨骼检测数据"""
        try:
            if not self.data_queue.empty():
                self.current_pose_results, self.current_frame = self.data_queue.get()
                # 使用PoseActionDetector处理骨骼数据
                self.act = self.pose_detector.process_frame()
        except Exception as e:
            print(f"骨骼数据更新错误: {e}")
            pass

    def scale_position(self, x, y):
        """将世界坐标转换为缩放后的屏幕坐标"""
        scaled_x = int(x * SCALE_X)
        scaled_y = int(y * SCALE_Y)
        return scaled_x, scaled_y

    def scale_size(self, width, height):
        """缩放尺寸"""
        scaled_width = int(width * SCALE_X)
        scaled_height = int(height * SCALE_Y)
        return scaled_width, scaled_height

    def create_level(self):
        """
        创建关卡平台 - 已由 PlatformManager 处理
        """
        pass  # 不再需要手动创建平台，由 PlatformManager 处理

    def generate_platforms(self, start_y, end_y):
        """
        生成垂直平台 - 向上攀爬游戏
        """
        return self.platform_manager.generate_platforms_above(start_y, end_y)

    def handle_events(self):
        """
        处理所有游戏事件
        """
        global FORWARD_RIGHT

        for event in pygame.event.get():
            # 鼠标右键点击切换移动方向（修改部分）
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:  # 3是右键
                if self.game_state == "playing":
                    self.player.toggle_direction()  # 调用新增的方向切换方法
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == pygame.BUTTON_RIGHT:
                player.FORWARD_RIGHT = player.FORWARD_RIGHT * -1
            if event.type == pygame.MOUSEBUTTONDOWN and self.game_state == "playing":
                if event.button == 2:
                    FORWARD_RIGHT = FORWARD_RIGHT * -1

            if event.type == pygame.KEYDOWN:
                if self.game_state == "menu":
                    if event.key == pygame.K_RETURN:
                        self.start_game()
                elif self.game_state == "playing":
                    if event.key == pygame.K_x or event.key == pygame.K_j:
                        self.player.shoot(self.bullets)
                elif self.game_state == "game_over":
                    if event.key == pygame.K_r:
                        self.restart_game()
                    elif event.key == pygame.K_ESCAPE:
                        self.game_state = "menu"

            if event.type == pygame.MOUSEWHEEL and self.game_state == "playing":
                self.player.handle_mouse_wheel(event.y)

            if event.type == pygame.MOUSEBUTTONDOWN and self.game_state == "playing":
                if event.button == 1:
                    self.player.shoot(self.bullets)

        keys = pygame.key.get_pressed()
        mouse_buttons = pygame.mouse.get_pressed()

        if keys[pygame.K_x] or keys[pygame.K_j]:
            self.player.shoot(self.bullets)

        if mouse_buttons[0]:
            self.player.shoot(self.bullets)

        return True

    def start_game(self):
        """
        开始新游戏
        """
        self.game_state = "playing"

        # 确保地面平台存在 - 使用世界坐标
        if not self.platform_manager.ground_platform:
            # 地面平台使用世界坐标，初始位置在屏幕底部
            ground_y = SCREEN_HEIGHT - PLATFORM_HEIGHT
            self.platform_manager.ground_platform = Platform(0, ground_y, SCREEN_WIDTH, PLATFORM_HEIGHT, is_ground=True)
            self.platform_manager.platforms.append(self.platform_manager.ground_platform)

        # 玩家站在地面平台上
        self.player.initialize_aim_angle()

        self.bullets.clear()
        self.enemy_bullets.clear()
        self.enemies.clear()
        self.powerups.clear()
        self.particles.clear()

        self.level = 1
        self.enemies_killed = 0

    def restart_game(self):
        """
        重新开始游戏
        """
        self.start_game()

    def spawn_enemy(self):
        """
        敌人生成系统

        生成规则:
        - 基于世界坐标生成敌人
        - 在玩家前方一定距离生成
        """
        if self.enemy_spawn_timer <= 0:
            # ========== 确定敌人类型 ==========
            enemy_type = 1  # 默认基础士兵

            if self.level >= 2 and random.randint(0, 3) == 0:  # 25%概率生成重装士兵
                enemy_type = 2
            elif self.level >= 3 and random.randint(0, 9) == 0:  # 10%概率生成Boss
                enemy_type = 3

            # ========== 确定生成位置 ==========
            # 从屏幕两边生成敌人
            if random.random() < 0.5:  # 50%概率从左边生成
                spawn_x = -50  # 屏幕左边外
            else:  # 50%概率从右边生成
                spawn_x = SCREEN_WIDTH + 50  # 屏幕右边外

            spawn_y = self.player.y + random.randint(-300, 300)  # 在玩家附近生成

            # 尝试找到一个平台来生成敌人
            for platform in self.platform_manager.platforms:
                if (platform.x <= spawn_x <= platform.x + platform.width and
                        abs(platform.y - spawn_y) < 100):  # 在平台附近
                    spawn_y = platform.y - 50
                    break

            # ========== 创建敌人 ==========
            self.enemies.append(Enemy(spawn_x, spawn_y,self.platform_manager.platforms,enemy_type=enemy_type))

            # ========== 设置下次生成时间 ==========
            if enemy_type == 3:  # Boss生成间隔较长
                self.enemy_spawn_timer = 600
            else:
                # 随关卡提升生成频率加快
                self.enemy_spawn_timer = max(60, 180 - self.level * 20)
        else:
            self.enemy_spawn_timer -= 1

    def spawn_powerup(self):
        """
        道具生成系统
        """
        if self.powerup_spawn_timer <= 0:
            if random.randint(0, 15) == 0:
                powerup_type = random.randint(1, 3)
                spawn_x = random.randint(100, SCREEN_WIDTH - 100)
                spawn_y = 100
                self.powerups.append(PowerUp(spawn_x, spawn_y, powerup_type))

            self.powerup_spawn_timer = 700
        else:
            self.powerup_spawn_timer -= 1

    def check_viewport_scroll(self):
        """
        检查并处理视口滚动 - 垂直向上游戏（类似敲冰块）
        """
        target_player_screen_y = SCREEN_HEIGHT * 2 // 3  # 玩家在屏幕Y轴的固定位置
        self.viewport_y = self.player.y - target_player_screen_y  # 允许负值向上滚动

    def check_platform_generation(self):
        """
        检查是否需要生成新平台 - 垂直向上游戏
        """
        if not hasattr(self.platform_manager, 'highest_platform_y'):
            self.platform_manager.highest_platform_y = SCREEN_HEIGHT - 200

        height_diff = self.player.y - self.platform_manager.highest_platform_y

        if height_diff > 20:  # 非常提前触发（约0.2-0.5个平台高度）
            start_y = self.platform_manager.highest_platform_y - 100
            end_y = start_y - 800  # 大幅增加生成范围以提高密度
            old_count = len(self.platforms)
            self.platform_manager.generate_platforms_above(start_y, end_y)
            new_count = len(self.platforms)

        if len(self.platforms) > 150:  # 进一步减少清理阈值，避免过早清理
            self.platform_manager.clean_up_offscreen_platforms(self.player.y)

    def update_bullets(self):
        """
        更新所有子弹状态并处理碰撞检测
        """
        # 更新玩家子弹
        for bullet in self.bullets[:]:  # 使用切片创建副本以安全删除
            bullet.update()

            # 检查是否出屏幕
            if bullet.is_off_screen():
                self.bullets.remove(bullet)
                continue

            # 绘制子弹（应用垂直视口偏移）
            screen_y = bullet.y - self.viewport_y
            bullet.draw(self.screen, bullet.x, screen_y)

            # 检测与敌人的碰撞（仅玩家子弹）
            if bullet.is_player_bullet:
                for enemy in self.enemies[:]:
                    if (enemy.x < bullet.x + bullet.width and
                            enemy.x + enemy.width > bullet.x and
                            enemy.y < bullet.y + bullet.height and
                            enemy.y + enemy.height > bullet.y):

                        # 敌人受伤
                        if enemy.take_damage(bullet.damage):
                            self.enemies.remove(enemy)
                            self.enemies_killed += 1
                            # 可以在这里添加得分逻辑

                        # 移除子弹
                        if bullet in self.bullets:
                            self.bullets.remove(bullet)
                        break

        # 更新敌人子弹
        for bullet in self.enemy_bullets[:]:
            bullet.update()

            # 检查是否出屏幕
            if bullet.is_off_screen():
                self.enemy_bullets.remove(bullet)
                continue

            # 绘制子弹（应用垂直视口偏移）
            screen_y = bullet.y - self.viewport_y
            bullet.draw(self.screen, bullet.x, screen_y)

            # 检测与玩家的碰撞
            if (self.player.x < bullet.x + bullet.width and
                    self.player.x + self.player.width > bullet.x and
                    self.player.y < bullet.y + bullet.height and
                    self.player.y + self.player.height > bullet.y):

                self.player.take_damage(bullet.damage)
                self.enemy_bullets.remove(bullet)

                # 检查玩家是否死亡
                if self.player.health <= 0:
                    self.game_state = "game_over"

    def update_enemies(self):
        """
        更新所有敌人状态并处理射击逻辑
        """
        for enemy in self.enemies[:]:
            # 更新敌人位置和状态
            enemy.update(self.platforms, self.player)

            # 敌人射击
            enemy.shoot(self.enemy_bullets, self.player)

            # 绘制敌人（应用垂直视口偏移）
            screen_y = enemy.y - self.viewport_y
            enemy.draw(self.screen, enemy.x, screen_y)

            # 移除玩家碰撞检测
            if (self.player.x < enemy.x + enemy.width and
                    self.player.x + enemy.width > enemy.x and
                    self.player.y < enemy.y + enemy.height and
                    self.player.y + enemy.height > enemy.y and
                    self.player.invulnerable <= 0):

                self.player.take_damage(10)
                self.player.invulnerable = 60  # 短暂无敌时间

                # 检查玩家是否死亡
                if self.player.health <= 0:
                    self.game_state = "game_over"

    def update_game(self):
        """
        游戏逻辑更新 - 每帧调用
        """
        if self.game_state != "playing":
            return

        # 检查是否滚动视口
        self.check_viewport_scroll()
        self.player.act = self.act
        # 检查是否需要生成新平台（在玩家更新之前）
        self.check_platform_generation()

        # ========== 更新玩家 ==========
        self.player.update(self.platforms)

        # ========== 生成系统 ==========
        self.spawn_enemy()
        self.spawn_powerup()

        # ========== 更新子弹 ==========
        for bullet in self.bullets[:]:  # 使用切片复制避免修改列表时出错
            bullet.update()
            if bullet.is_off_screen():
                self.bullets.remove(bullet)

        # 敌人子弹
        for bullet in self.enemy_bullets[:]:
            bullet.update()
            if bullet.is_off_screen():
                self.enemy_bullets.remove(bullet)

        # ========== 更新敌人 ==========
        for enemy in self.enemies[:]:
            enemy.update(self.platforms, self.player)
            enemy.shoot(self.enemy_bullets, self.player)

            # 移除离屏幕太远的敌人
            if enemy.x < -200:
                self.enemies.remove(enemy)

        # ========== 更新道具 ==========
        for powerup in self.powerups[:]:
            powerup.update(self.platforms)
            if powerup.y > SCREEN_HEIGHT:  # 掉出屏幕底部
                self.powerups.remove(powerup)

        # ========== 更新粒子效果 ==========
        for particle in self.particles[:]:
            particle.update()
            if particle.life <= 0:
                self.particles.remove(particle)

        # ========== 碰撞检测 ==========
        self.check_collisions()

        # ========== 游戏状态检查 ==========
        # 检查游戏结束
        if self.player.health <= 0:
            self.game_state = "game_over"

        # 检查关卡进度 (每关需要击杀10个敌人)
        if self.enemies_killed >= self.level * 10:
            self.level += 1
            self.enemies_killed = 0

    def check_collisions(self):
        """
        碰撞检测系统
        """
        for bullet in self.bullets[:]:
            for enemy in self.enemies[:]:
                if (bullet.x < enemy.x + enemy.width and
                        bullet.x + enemy.width > enemy.x and
                        bullet.y < enemy.y + enemy.height and
                        bullet.y + enemy.height > enemy.y):

                    if not bullet.is_laser:
                        self.bullets.remove(bullet)

                    if enemy.take_damage(bullet.damage):
                        self.enemies.remove(enemy)
                        self.player.score += enemy.score_value
                        self.enemies_killed += 1

                        for _ in range(8):
                            self.particles.append(Particle(
                                enemy.x + enemy.width // 2,
                                enemy.y + enemy.height // 2,
                                enemy.color
                            ))

                        if random.randint(0, 4) == 0:
                            powerup_type = random.randint(1, 3)
                            self.powerups.append(PowerUp(
                                enemy.x + enemy.width // 2,
                                enemy.y,
                                powerup_type
                            ))
                    break

        for bullet in self.enemy_bullets[:]:
            if (bullet.x < self.player.x + self.player.width and
                    self.player.x + self.player.width > self.player.x and
                    bullet.y < self.player.y + self.player.height and
                    bullet.y + self.player.height > self.player.y):

                self.enemy_bullets.remove(bullet)

                if self.player.take_damage(1):
                    for _ in range(5):
                        self.particles.append(Particle(
                            self.player.x + self.player.width // 2,
                            self.player.y + self.player.height // 2,
                            RED
                        ))

        for powerup in self.powerups[:]:
            if (self.player.x < powerup.x + powerup.width and
                    self.player.x + powerup.width > powerup.x and
                    self.player.y < powerup.y + powerup.height and
                    self.player.y + powerup.height > powerup.y):

                self.powerups.remove(powerup)

                if powerup.type == 1:
                    self.player.health = min(self.player.max_health, self.player.health + 25)
                elif powerup.type == 2:
                    self.player.weapon_type = min(3, self.player.weapon_type + 1)
                else:
                    self.player.score += 500

                for _ in range(6):
                    self.particles.append(Particle(
                        powerup.x + powerup.width // 2,
                        powerup.y + powerup.height // 2,
                        powerup.color
                    ))

        for enemy in self.enemies:
            if (self.player.x < enemy.x + enemy.width and
                    self.player.x + enemy.width > enemy.x and
                    self.player.y < enemy.y + enemy.height and
                    self.player.y + enemy.height > enemy.y):

                if self.player.take_damage(2):
                    for _ in range(5):
                        self.particles.append(Particle(
                            self.player.x + self.player.width // 2,
                            self.player.y + self.player.height // 2,
                            RED
                        ))

    def draw_skeleton_area(self, screen):
        """绘制左侧骨骼信息区域 - 显示骨骼检测信息和骨骼绘制"""
        # 绘制左侧背景
        pygame.draw.rect(screen, (30, 30, 30), (0, 0, SKELETON_AREA_WIDTH, SCREEN_HEIGHT))
        pygame.draw.rect(screen, WHITE, (0, 0, SKELETON_AREA_WIDTH, SCREEN_HEIGHT), 2)
        
        # 绘制标题
        title_text = self.font_medium.render("骨骼检测", True, WHITE)
        screen.blit(title_text, (10, 10))
        
        # 绘制骨骼
        if self.current_pose_results is not None and len(self.current_pose_results) > 0:
            try:
                keypoints = self.current_pose_results[0].keypoints
                if keypoints is not None and len(keypoints.data) > 0:
                    self.draw_skeleton(screen, keypoints.data[0].cpu().numpy())
            except:
                pass
        
        # 在底部显示简化的信息
        info_y = SCREEN_HEIGHT - 120
        
        # 动作状态
        action_text = self.font_small.render(f"动作: {self.act['action']}", True, YELLOW)
        screen.blit(action_text, (10, info_y))
        
        move_text = self.font_small.render(f"移动: {self.act['move']}", True, YELLOW)
        screen.blit(move_text, (10, info_y + 20))
        
        jump_text = self.font_small.render(f"跳跃: {'是' if self.act['jumping'] else '否'}", True, YELLOW)
        screen.blit(jump_text, (10, info_y + 40))
        
        # 角度信息
        torso_text = self.font_small.render(f"躯干: {self.act['torso_angle']:.1f}°", True, CYAN)
        screen.blit(torso_text, (10, info_y + 60))
        
        knee_text = self.font_small.render(f"膝盖: {self.act['knee_angle']:.1f}°", True, CYAN)
        screen.blit(knee_text, (10, info_y + 80))
        
        # 检测状态
        if self.current_pose_results is not None and len(self.current_pose_results) > 0:
            try:
                keypoints = self.current_pose_results[0].keypoints
                if keypoints is not None and len(keypoints.data) > 0:
                    status_text = self.font_small.render("检测: 正常", True, GREEN)
                    screen.blit(status_text, (10, info_y + 100))
                else:
                    status_text = self.font_small.render("检测: 无人", True, RED)
                    screen.blit(status_text, (10, info_y + 100))
            except:
                status_text = self.font_small.render("检测: 错误", True, RED)
                screen.blit(status_text, (10, info_y + 100))
        else:
            status_text = self.font_small.render("检测: 等待", True, GRAY)
            screen.blit(status_text, (10, info_y + 100))

    def draw_skeleton(self, screen, keypoints):
        """绘制骨骼"""
        if keypoints is None or len(keypoints) < 17:
            return
        
        # 骨骼连接关系 (COCO格式)
        skeleton_connections = [
            (0, 1), (0, 2), (1, 3), (2, 4),  # 头部
            (5, 6), (5, 11), (6, 12), (11, 12),  # 躯干
            (5, 7), (7, 9),  # 左臂
            (6, 8), (8, 10),  # 右臂
            (11, 13), (13, 15),  # 左腿
            (12, 14), (14, 16)   # 右腿
        ]
        
        # 计算缩放比例
        scale_x = (SKELETON_AREA_WIDTH - 40) / 640  # 假设原始图像宽度为640
        scale_y = (SCREEN_HEIGHT - 200) / 480  # 假设原始图像高度为480
        
        # 绘制骨骼连接
        for start_idx, end_idx in skeleton_connections:
            if (start_idx < len(keypoints) and end_idx < len(keypoints) and
                keypoints[start_idx][2] > 0.1 and keypoints[end_idx][2] > 0.1):  # 置信度阈值
                
                start_point = keypoints[start_idx]
                end_point = keypoints[end_idx]
                
                # 缩放坐标
                start_x = int(start_point[0] * scale_x) + 20
                start_y = int(start_point[1] * scale_y) + 50
                end_x = int(end_point[0] * scale_x) + 20
                end_y = int(end_point[1] * scale_y) + 50
                
                # 绘制连接线
                pygame.draw.line(screen, (0, 200, 255), (start_x, start_y), (end_x, end_y), 3)
        
        # 绘制关键点
        for i, point in enumerate(keypoints):
            if point[2] > 0.1:  # 置信度阈值
                x = int(point[0] * scale_x) + 20
                y = int(point[1] * scale_y) + 50
                
                # 绘制关键点圆圈
                pygame.draw.circle(screen, (255, 0, 0), (x, y), 5)

    def draw_ui(self, screen):
        """
        绘制用户界面
        """
        # 调整UI位置到游戏区域，并应用缩放
        ui_x = SKELETON_AREA_WIDTH + int(20 * SCALE_X)
        health_bar_width = int(200 * SCALE_X)
        health_bar_height = int(20 * SCALE_Y)
        health_percentage = self.player.health / self.player.max_health

        pygame.draw.rect(screen, RED, (ui_x, int(20 * SCALE_Y), health_bar_width, health_bar_height))
        pygame.draw.rect(screen, GREEN, (ui_x, int(20 * SCALE_Y), int(health_bar_width * health_percentage), health_bar_height))
        pygame.draw.rect(screen, WHITE, (ui_x, int(20 * SCALE_Y), health_bar_width, health_bar_height), 2)

        health_text = self.font_small.render(f"Health: {self.player.health}/{self.player.max_health}", True, WHITE)
        screen.blit(health_text, (ui_x, int(45 * SCALE_Y)))

        score_text = self.font_medium.render(f"Score: {self.player.score}", True, WHITE)
        screen.blit(score_text, (ui_x, int(70 * SCALE_Y)))

        level_text = self.font_medium.render(f"Level: {self.level}", True, WHITE)
        screen.blit(level_text, (ui_x, int(100 * SCALE_Y)))

        weapon_names = ["", "Normal", "Spread", "Laser"]
        weapon_text = self.font_small.render(f"Weapon: {weapon_names[self.player.weapon_type]}", True, WHITE)
        screen.blit(weapon_text, (ui_x, int(130 * SCALE_Y)))

    def draw_menu(self, screen):
        """
        绘制主菜单
        """
        # 绘制游戏区域背景
        game_area_rect = pygame.Rect(SKELETON_AREA_WIDTH, 0, GAME_AREA_WIDTH, SCREEN_HEIGHT)
        pygame.draw.rect(screen, BLACK, game_area_rect)

        # 计算游戏区域中心
        game_center_x = SKELETON_AREA_WIDTH + GAME_AREA_WIDTH // 2

        title_text = self.font_large.render("朴同志大冒险", True, WHITE)
        title_rect = title_text.get_rect(center=(game_center_x, SCREEN_HEIGHT // 2 - int(100 * SCALE_Y)))
        screen.blit(title_text, title_rect)

        subtitle_text = self.font_medium.render("骨骼检测版", True, CYAN)
        subtitle_rect = subtitle_text.get_rect(center=(game_center_x, SCREEN_HEIGHT // 2 - int(60 * SCALE_Y)))
        screen.blit(subtitle_text, subtitle_rect)

        start_text = self.font_medium.render("按 ENTER 开始游戏", True, GREEN)
        start_rect = start_text.get_rect(center=(game_center_x, SCREEN_HEIGHT // 2))
        screen.blit(start_text, start_rect)

        instructions = [
            "新功能:",
            "• 骨骼检测控制角色移动",
            "• 摄像头实时检测身体姿态",
            "• 左侧显示检测信息",
            "• 右侧进行游戏",
            "",
            "控制方式:",
            "• WASD 或方向键移动",
            "• 鼠标滚轮瞄准",
            "• 左键、X 或 J 射击",
            "• 空格键跳跃"
        ]

        for i, instruction in enumerate(instructions):
            if instruction == "":
                continue
            color = YELLOW if instruction.endswith(":") else WHITE
            instruction_surface = self.font_small.render(instruction, True, color)
            screen.blit(instruction_surface, (game_center_x - 150, GAME_AREA_WIDTH // 2 + 50 + i * 25))

    def draw_game_over(self, screen):
        """
        绘制游戏结束界面
        """
        # 绘制游戏区域背景
        game_area_rect = pygame.Rect(SKELETON_AREA_WIDTH, 0, GAME_AREA_WIDTH, SCREEN_HEIGHT)
        pygame.draw.rect(screen, BLACK, game_area_rect)

        # 计算游戏区域中心
        game_center_x = SKELETON_AREA_WIDTH + GAME_AREA_WIDTH // 2

        game_over_text = self.font_large.render("游戏结束", True, RED)
        game_over_rect = game_over_text.get_rect(center=(game_center_x, SCREEN_HEIGHT // 2 - int(100 * SCALE_Y)))
        screen.blit(game_over_text, game_over_rect)

        score_text = self.font_medium.render(f"最终得分: {self.player.score}", True, WHITE)
        score_rect = score_text.get_rect(center=(game_center_x, SCREEN_HEIGHT // 2 - int(50 * SCALE_Y)))
        screen.blit(score_text, score_rect)

        level_text = self.font_medium.render(f"达到关卡: {self.level}", True, WHITE)
        level_rect = level_text.get_rect(center=(game_center_x, SCREEN_HEIGHT // 2 - int(10 * SCALE_Y)))
        screen.blit(level_text, level_rect)

        restart_text = self.font_medium.render("按 R 重新开始", True, GREEN)
        restart_rect = restart_text.get_rect(center=(game_center_x, SCREEN_HEIGHT // 2 + int(30 * SCALE_Y)))
        screen.blit(restart_text, restart_rect)

        menu_text = self.font_medium.render("按 ESC 返回菜单", True, YELLOW)
        menu_rect = menu_text.get_rect(center=(game_center_x, SCREEN_HEIGHT // 2 + int(70 * SCALE_Y)))
        screen.blit(menu_text, menu_rect)

    def draw(self):
        """
        主渲染函数 - 根据游戏状态绘制相应界面
        """
        self.screen.fill(BLACK)  # 假设BLACK是已定义的黑色常量

        # 绘制左侧骨骼信息区域
        self.draw_skeleton_area(self.screen)

        if self.game_state == "menu":
            self.draw_menu(self.screen)

        elif self.game_state == "playing":
            # ========== 绘制游戏区域背景 ==========
            game_area_rect = pygame.Rect(SKELETON_AREA_WIDTH, 0, GAME_AREA_WIDTH, SCREEN_HEIGHT)
            pygame.draw.rect(self.screen, BLACK, game_area_rect)

            # ========== 绘制游戏对象 (基于垂直视口位置，添加水平偏移和缩放) ==========
            # 平台
            for platform in self.platform_manager.platforms:
                if platform.is_ground:
                    # 地面平台始终绘制在屏幕底部，但使用世界坐标进行碰撞检测
                    screen_y = SCREEN_HEIGHT - int(PLATFORM_HEIGHT * SCALE_Y)
                    scaled_x, scaled_y = self.scale_position(platform.x, 0)
                    platform.draw(self.screen, scaled_x + SKELETON_AREA_WIDTH, screen_y)
                else:
                    # 普通平台受视口影响
                    screen_y = platform.y - self.viewport_y
                    if -platform.height <= screen_y <= SCREEN_HEIGHT:
                        scaled_x, scaled_y = self.scale_position(platform.x, screen_y)
                        platform.draw(self.screen, scaled_x + SKELETON_AREA_WIDTH, scaled_y)

            # 玩家 (基于垂直视口位置，添加水平偏移和缩放)
            player_screen_y = self.player.y - self.viewport_y
            if 0 <= player_screen_y <= SCREEN_HEIGHT:
                scaled_x, scaled_y = self.scale_position(self.player.x, player_screen_y)
                self.player.draw(self.screen, scaled_x + SKELETON_AREA_WIDTH, scaled_y)

            # 子弹 (基于垂直视口位置，添加水平偏移和缩放)
            for bullet in self.bullets + self.enemy_bullets:
                screen_y = bullet.y - self.viewport_y
                if -bullet.height <= screen_y <= SCREEN_HEIGHT:
                    scaled_x, scaled_y = self.scale_position(bullet.x, screen_y)
                    bullet.draw(self.screen, scaled_x + SKELETON_AREA_WIDTH, scaled_y)

            # 敌人 (基于垂直视口位置，添加水平偏移和缩放)
            for enemy in self.enemies:
                screen_y = enemy.y - self.viewport_y
                if -enemy.height <= screen_y <= SCREEN_HEIGHT:
                    scaled_x, scaled_y = self.scale_position(enemy.x, screen_y)
                    enemy.draw(self.screen, scaled_x + SKELETON_AREA_WIDTH, scaled_y)

            # 道具 (基于垂直视口位置，添加水平偏移和缩放)
            for powerup in self.powerups:
                screen_y = powerup.y - self.viewport_y
                if -powerup.height <= screen_y <= SCREEN_HEIGHT:
                    scaled_x, scaled_y = self.scale_position(powerup.x, screen_y)
                    powerup.draw(self.screen, scaled_x + SKELETON_AREA_WIDTH, scaled_y)

            # 粒子效果 (基于垂直视口位置，添加水平偏移和缩放)
            for particle in self.particles:
                screen_y = particle.y - self.viewport_y
                if -10 <= screen_y <= SCREEN_HEIGHT:
                    scaled_x, scaled_y = self.scale_position(particle.x, screen_y)
                    particle.draw(self.screen, scaled_x + SKELETON_AREA_WIDTH, scaled_y)

            # ========== 绘制UI ==========
            self.draw_ui(self.screen)

        elif self.game_state == "game_over":
            self.draw_game_over(self.screen)

        pygame.display.flip()

    def run(self):
        """
        主游戏循环
        """
        print("start_main")
        self.running = True
        while self.running:
            self.running = self.handle_events()

            # 更新骨骼检测数据
            self.update_skeleton_data()

            if self.game_state == "playing":
                # 检查视口滚动（视角跟随）
                self.check_viewport_scroll()
                # 检查是否需要生成新平台（在玩家更新之前）
                self.check_platform_generation()

                # 更新游戏状态
                self.player.update(self.platform_manager.platforms)

                self.update_bullets()
                self.update_enemies()
                self.spawn_enemy()
                self.spawn_powerup()

            # 绘制游戏
            self.draw()
            self.clock.tick(60)

        pygame.quit()
