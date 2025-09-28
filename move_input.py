import numpy as np
from collections import deque
from settings import *


def get_midpoint(p1, p2):
    """计算两个点的中点"""
    if np.any(np.isnan(p1)) or np.any(np.isnan(p2)):
        return None
    return (p1 + p2) / 2


def calculate_torso_angle(shoulder_mid, hip_mid):
    """计算躯干倾斜角度 (相对于垂直方向) - 修正版"""
    # 在图像坐标系中，垂直向上为负y方向
    vertical = np.array([0, -1])  # 修正：垂直向上向量

    # 计算从髋到肩的向量（躯干方向）
    torso_vector = shoulder_mid - hip_mid

    # 归一化向量
    if np.linalg.norm(torso_vector) < 1e-5:  # 避免除以零
        return 0
    torso_vector_norm = torso_vector / np.linalg.norm(torso_vector)

    # 计算与垂直方向的夹角
    dot_product = np.dot(torso_vector_norm, vertical)
    dot_product = np.clip(dot_product, -1.0, 1.0)  # 确保在有效范围内
    angle = np.degrees(np.arccos(dot_product))

    return angle


def calculate_knee_angle(hip, knee, ankle):
    """计算膝角"""
    # 计算大腿向量（髋到膝）和小腿向量（膝到踝）
    thigh_vector = knee - hip
    shin_vector = ankle - knee

    # 归一化
    thigh_norm = thigh_vector / np.linalg.norm(thigh_vector)
    shin_norm = shin_vector / np.linalg.norm(shin_vector)

    # 计算夹角
    dot_product = np.dot(thigh_norm, shin_norm)
    angle = np.degrees(np.arccos(np.clip(dot_product, -1.0, 1.0)))

    return angle


def calculate_leg_length(hip, ankle):
    """计算腿部长度（髋到踝的距离）"""
    return np.linalg.norm(ankle - hip)


class PoseActionDetector:
    def __init__(self, data_queue):
        # 初始化YOLOv8姿态模型
        self.data_queue = data_queue
        # 关键点索引 (COCO格式)
        self.LEFT_SHOULDER = 5
        self.RIGHT_SHOULDER = 6
        self.LEFT_HIP = 11
        self.RIGHT_HIP = 12
        self.LEFT_KNEE = 13
        self.RIGHT_KNEE = 14
        self.LEFT_ANKLE = 15
        self.RIGHT_ANKLE = 16

        # 初始化跟踪变量
        self.ankle_positions = deque(maxlen=10)  # 存储踝关节位置历史
        self.hip_positions = deque(maxlen=10)  # 存储髋关节位置历史
        self.knee_angles_history = deque(maxlen=5)  # 存储膝角历史
        self.action_history = deque(maxlen=10)  # 动作历史记录

        # 基准值（在站立状态下初始化）
        self.standing_leg_length = None
        self.standing_torso_angle = 0  # 默认0度（直立）

    def detect_action(self, torso_angle, ankle_speed_y):
        """按照优先级顺序检测动作"""
        # 1. 跳跃检测（最高优先级）
        is_jumping = False
        if abs(ankle_speed_y) > 25:  # 脚部快速运动（上升或下降）
            is_jumping = True

        # 2. 通过躯干倾角判断移动状态
        # 如果没有基准躯干角度，使用默认值0度（直立）
        base_torso = self.standing_torso_angle if self.standing_torso_angle is not None else 0

        # 计算相对于基准的躯干倾角变化
        torso_delta = torso_angle - base_torso
        if torso_delta < 2.5:  # 躯干基本直立（变化小于5度）
            move_state = "standing"
        elif 2.5 <= torso_delta < 12:  # 躯干轻微前倾
            move_state = "walking"
        elif torso_delta >= 12:  # 躯干明显前倾
            move_state = "running"
        else:
            move_state = "standing"  # 默认状态

        # 返回字典格式的动作状态
        return {'move': move_state, 'jumping': is_jumping}

    def process_frame(self):
        """处理一帧图像并返回动作状态"""
        # 运行姿态估计
        results = self.data_queue.get()[0]
        if results[0].keypoints is not None and len(results[0].keypoints.xy) > 0:
            # 获取第一个人的关键点
            kpts = results[0].keypoints.xy[0].cpu().numpy()
            conf = results[0].keypoints.conf[0].cpu().numpy()
            # 提取所需关键点
            left_hip = kpts[self.LEFT_HIP]
            right_hip = kpts[self.RIGHT_HIP]
            left_knee = kpts[self.LEFT_KNEE]
            right_knee = kpts[self.RIGHT_KNEE]
            left_ankle = kpts[self.LEFT_ANKLE]
            right_ankle = kpts[self.RIGHT_ANKLE]
            left_shoulder = kpts[self.LEFT_SHOULDER]
            right_shoulder = kpts[self.RIGHT_SHOULDER]
            if conf[self.LEFT_ANKLE] < 0.2 and conf[self.RIGHT_ANKLE] < 0.2:
                return {
                    'action': 'unknown',
                    'move': 'unknown',
                    'jumping': False,
                    'torso_angle': 0,
                    'knee_angle': 0,
                    'ankle_speed_y': 0
                }
            if left_hip is not None and right_hip is not None:
                # 计算中点
                hip_mid = get_midpoint(left_hip, right_hip)
                ankle_mid = get_midpoint(left_ankle, right_ankle)
                shoulder_mid = get_midpoint(left_shoulder, right_shoulder)
            else:
                return {
                    'action': 'unknown',
                    'move': 'unknown',
                    'jumping': False,
                    'torso_angle': 0,
                    'knee_angle': 0,
                    'ankle_speed_y': 0
                }

            if hip_mid is not None and ankle_mid is not None and shoulder_mid is not None:
                # 计算关键参数
                torso_angle = calculate_torso_angle(shoulder_mid, hip_mid)
                left_knee_angle = calculate_knee_angle(left_hip, left_knee, left_ankle)
                right_knee_angle = calculate_knee_angle(right_hip, right_knee, right_ankle)
                knee_angle = (left_knee_angle + right_knee_angle) / 2  # 平均膝角

                # 计算当前腿部长度（使用相对比例）
                current_leg_length = calculate_leg_length(hip_mid, ankle_mid)
                # 记录位置历史
                self.ankle_positions.append(ankle_mid.copy())
                self.hip_positions.append(hip_mid.copy())
                self.knee_angles_history.append(knee_angle)

                # 计算脚部y方向速度（上升/下降）
                ankle_speed_y = 0
                if len(self.ankle_positions) > 1:
                    # y坐标变化（图像中y向下为正，所以负值表示上升）
                    ankle_speed_y = self.ankle_positions[-2][1] - self.ankle_positions[-1][1]

                # 检测动作
                action_dict = self.detect_action(
                    torso_angle, ankle_speed_y
                )

                # 为了兼容历史记录，将动作表示为字符串
                action_str = action_dict['move']
                if action_dict['jumping']:
                    action_str = "jumping"

                self.action_history.append(action_str)

                # 使用历史记录平滑动作检测
                if len(self.action_history) >= 5:
                    # 取最近5帧中最常见的动作
                    action_counts = {}
                    for action in self.action_history:
                        action_counts[action] = action_counts.get(action, 0) + 1
                    smooth_action = max(action_counts.items(), key=lambda x: x[1])[0]
                else:
                    smooth_action = action_str

                # 更新基准值（如果是稳定的站立状态）
                if (smooth_action == "standing" and
                        len(self.ankle_positions) > 3 and
                        abs(ankle_speed_y) < 2):  # 脚部基本静止
                    if self.standing_leg_length is None:
                        self.standing_leg_length = current_leg_length
                    else:
                        # 平滑更新基准值
                        self.standing_leg_length = 0.9 * self.standing_leg_length + 0.1 * current_leg_length

                    if self.standing_torso_angle is None:
                        self.standing_torso_angle = torso_angle
                    else:
                        self.standing_torso_angle = 0.9 * self.standing_torso_angle + 0.1 * torso_angle

                # 返回动作状态
                return {
                    'action': smooth_action,
                    'move': action_dict['move'],
                    'jumping': action_dict['jumping'],
                    'torso_angle': torso_angle,
                    'knee_angle': knee_angle,
                    'ankle_speed_y': ankle_speed_y
                }

        # 如果没有检测到关键点，返回默认状态
        return {
            'action': 'unknown',
            'move': 'unknown',
            'jumping': False,
            'torso_angle': 0,
            'knee_angle': 0,
            'ankle_speed_y': 0
        }
