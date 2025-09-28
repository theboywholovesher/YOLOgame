# -*- coding: utf-8 -*-
"""
游戏设置和常量定义
"""
import threading

# ==================== 游戏常量 ====================
# ==================== 屏幕设置 ====================
SCREEN_WIDTH = 1200  # 屏幕宽度 (调整到更合适的大小)
SCREEN_HEIGHT = 600  # 屏幕高度
GAME_AREA_WIDTH = 800  # 游戏区域宽度
SKELETON_AREA_WIDTH = 300  # 骨骼信息区域宽度
FPS = 60  # 帧率

# ==================== 缩放设置 ====================
# 原始游戏尺寸
ORIGINAL_SCREEN_WIDTH = 1000
ORIGINAL_SCREEN_HEIGHT = 800
# 缩放比例
SCALE_X = GAME_AREA_WIDTH / ORIGINAL_SCREEN_WIDTH  # 0.8
SCALE_Y = SCREEN_HEIGHT / ORIGINAL_SCREEN_HEIGHT   # 0.75

# ==================== 游戏物理 ====================
GRAVITY = 0.8  # 重力加速度
JUMP_STRENGTH = -15  # 跳跃力度
FORWARD_RIGHT = 1

# ==================== 颜色定义 ====================
BLACK = (0, 0, 0)  # 黑色
WHITE = (255, 255, 255)  # 白色
RED = (255, 0, 0)  # 红色
GREEN = (0, 255, 0)  # 绿色
BLUE = (0, 0, 255)  # 蓝色
YELLOW = (255, 255, 0)  # 黄色
ORANGE = (255, 165, 0)  # 橙色
BROWN = (139, 69, 19)  # 棕色
GRAY = (128, 128, 128)  # 灰色
CYAN = (0, 255, 255)  # 青色
LIGHT_BLUE = (173, 216, 230)  # 浅蓝色

# ==================== 游戏设置 ====================
PLAYER_SPEED = 5  # 玩家移动速度
BULLET_SPEED = 10  # 子弹速度
ENEMY_SPEED = 2  # 敌人移动速度
AIM_SENSITIVITY = 0.15  # 瞄准灵敏度（鼠标滚轮）

# ==================== 平台设置 ====================
PLATFORM_WIDTH = 100  # 平台宽度
PLATFORM_HEIGHT = 20  # 平台高度
PLATFORM_MIN_DISTANCE = 100  # 平台最小间距
PLATFORM_MAX_DISTANCE = 180  # 平台最大间距
PLATFORM_MIN_Y_DISTANCE = -80  # 平台最小垂直距离
PLATFORM_MAX_Y_DISTANCE = 80  # 平台最大垂直距离
POSE_LOCK = threading.Lock()
YOLO_POSE_RESULTS = None
YOLO_fame = None
