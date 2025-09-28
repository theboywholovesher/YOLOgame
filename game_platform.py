# -*- coding: utf-8 -*-
"""
改进的平台类 - 动态生成多层平台
"""
import random

import pygame
from settings import *


class Platform:
    """
    平台类 - 可跳跃的平台
    """

    def __init__(self, x, y, width=PLATFORM_WIDTH, height=PLATFORM_HEIGHT, is_ground=False, color=None):
        """
        初始化平台
        """
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.is_ground = is_ground  # 标记是否为地面平台
        self.rect = pygame.Rect(x, y, width, height)  # 碰撞矩形

    def draw(self, screen, screen_x=None, screen_y=None):
        """
        绘制平台
        """
        x = screen_x if screen_x is not None else self.x
        y = screen_y if screen_y is not None else self.y

        # 绘制平台主体 (棕色)
        pygame.draw.rect(screen, BROWN, (x, y, self.width, self.height))
        # 绘制平台边框 (黑色)
        pygame.draw.rect(screen, BLACK, (x, y, self.width, self.height), 2)

    def update_rect(self):
        """更新碰撞矩形位置"""
        self.rect.x = self.x
        self.rect.y = self.y


class PlatformManager:
    """平台管理器 - 动态生成平台"""

    def __init__(self):
        self.platforms = []  # 存储所有平台
        self.ground_platform = None
        self.highest_platform_y = 0  # 记录最高平台的世界坐标y值
        self.generate_initial_platforms()

    def generate_initial_platforms(self):
        """生成初始平台（包括地面平台和初始垂直平台）"""
        # 生成地面平台
        ground_y = SCREEN_HEIGHT
        ground_width = SCREEN_WIDTH * 2
        self.ground_platform = Platform(0, ground_y, ground_width, PLATFORM_HEIGHT, is_ground=True)
        self.platforms.append(self.ground_platform)

        # 生成初始垂直平台
        start_y = ground_y - 110
        end_y = start_y - 800  # 增加初始平台生成范围

        # 初始生成时不限制平台数量
        self._generate_platforms_without_limit(start_y, end_y)

    def _generate_platforms_without_limit(self, start_y, end_y):
        """无数量限制的平台生成方法，用于初始平台生成"""
        platforms = []
        y = start_y
        block_width = 50  # 每个小块的宽度
        block_height = PLATFORM_HEIGHT
        screen_blocks = SCREEN_WIDTH // block_width  # 游戏区域可容纳的小块数量
        # 定义初始平台的颜色列表（使用较暗的颜色）
        initial_platform_colors = [BROWN, GRAY, (100, 100, 100), (80, 80, 80)]
        color_index = 0

        while y > end_y:
            # 每层生成多个小块
            layer_blocks = []
            for i in range(screen_blocks):
                x = i * block_width
                # 创建平台并立即建立碰撞体积
                platform = Platform(x, y, block_width, block_height)
                platform.update_rect()  # 确保碰撞体积正确
                layer_blocks.append(platform)

            # 确保每层至少有一个缺口
            self._ensure_gaps(layer_blocks, block_width)

            # 在创建缺口后，为剩余的平台分配颜色
            for platform in layer_blocks:
                platform_color = initial_platform_colors[color_index % len(initial_platform_colors)]
                platform.color = platform_color
                color_index += 1

            platforms.extend(layer_blocks)

            # 平台层之间的垂直间距
            platform_gap = random.randint(130, 150)
            y -= platform_gap

        # 将新平台加入列表并确保碰撞体积正确
        self.platforms.extend(platforms)
        for platform in platforms:
            platform.update_rect()  # 确保碰撞体积正确

        # 更新最高平台位置
        if platforms:
            self.highest_platform_y = min(platform.y for platform in platforms)

    def generate_platforms_above(self, start_y, end_y):
        """在给定的y坐标范围生成平台，确保每层有缺口"""
        platforms = []
        y = start_y
        block_width = 50  # 每个小块的宽度
        block_height = PLATFORM_HEIGHT
        screen_blocks = SCREEN_WIDTH // block_width  # 同样修改为游戏区域宽度

        # 定义新平台的颜色列表
        new_platform_colors = [GREEN, BLUE, YELLOW, ORANGE, CYAN, LIGHT_BLUE]
        color_index = 0

        # 计算需要生成的平台层数
        platform_count = 0
        target_count = 100

        while y > end_y and platform_count < target_count:
            # 每层生成多个小块
            layer_blocks = []
            for i in range(screen_blocks):
                x = i * block_width
                # 创建平台并立即建立碰撞体积
                platform = Platform(x, y, block_width, block_height)
                platform.update_rect()  # 确保碰撞体积正确
                layer_blocks.append(platform)
                platform_count += 1
                if platform_count >= target_count:
                    break

            if platform_count >= target_count:
                break

            # 确保每层至少有一个缺口
            self._ensure_gaps(layer_blocks, block_width)

            # 在创建缺口后，为剩余的平台分配颜色
            for platform in layer_blocks:
                platform_color = new_platform_colors[color_index % len(new_platform_colors)]
                platform.color = platform_color
                color_index += 1

            platforms.extend(layer_blocks)

            # 平台层之间的垂直间距
            platform_gap = random.randint(130, 150)
            y -= platform_gap

        # 将新平台加入列表并确保碰撞体积正确
        self.platforms.extend(platforms)
        for platform in platforms:
            platform.update_rect()  # 再次确保碰撞体积正确

        # 更新最高平台位置
        if platforms:
            self.highest_platform_y = min(platform.y for platform in platforms)

    def get_statistics(self):
        """获取平台统计信息"""
        return {
            'total_platforms': len(self.platforms),
            'ground_platform': 1 if self.ground_platform else 0,
            'regular_platforms': len(self.platforms) - (1 if self.ground_platform else 0)
        }

    def _ensure_gaps(self, layer_blocks, block_width):
        """确保平台层有足够的缺口"""
        # 移除随机位置的平台块来创建缺口
        # 首先尝试生成两个缺口
        gap_count = 0

        # 第一次尝试生成缺口
        if len(layer_blocks) >= 4 and random.random() < 0.7:
            gap_start = random.randint(1, len(layer_blocks) - 3)
            # 移除两个相邻的块
            if gap_start < len(layer_blocks):
                layer_blocks.pop(gap_start)
            if gap_start < len(layer_blocks):
                layer_blocks.pop(gap_start)
            gap_count += 1

        # 第二次尝试生成缺口
        if len(layer_blocks) >= 4 and random.random() < 0.5:
            gap_start = random.randint(1, len(layer_blocks) - 3)
            # 移除两个相邻的块
            if gap_start < len(layer_blocks):
                layer_blocks.pop(gap_start)
            if gap_start < len(layer_blocks):
                layer_blocks.pop(gap_start)
            gap_count += 1

        # 如果仍然没有缺口，强制生成一个
        if gap_count == 0 and len(layer_blocks) >= 4:
            gap_start = random.randint(1, len(layer_blocks) - 3)
            # 移除两个相邻的块
            if gap_start < len(layer_blocks):
                layer_blocks.pop(gap_start)
            if gap_start < len(layer_blocks):
                layer_blocks.pop(gap_start)

    def clean_up_offscreen_platforms(self, player_y):
        """清理玩家下方过远的平台"""
        visible_range = SCREEN_HEIGHT * 10
        # 保存地面平台
        ground_platform = self.ground_platform

        # 临时移除地面平台
        if ground_platform in self.platforms:
            self.platforms.remove(ground_platform)

        # 清理超出范围的平台
        self.platforms = [
            p for p in self.platforms
            if player_y - visible_range < p.y < player_y + visible_range
        ]

        # 确保地面平台在列表中
        if ground_platform not in self.platforms:
            self.platforms.append(ground_platform)

    def update_platform_positions(self, scroll_x=0, scroll_y=0):
        """更新所有平台的位置和碰撞矩形"""
        for platform in self.platforms:
            if not platform.is_ground:
                # 应用滚动偏移
                platform.x -= scroll_x
                platform.y -= scroll_y
            # 更新碰撞矩形
            platform.update_rect()
