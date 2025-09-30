import threading
from collections import deque


class PoseActionDetector:
    def __init__(self, data_queue):
        self.current_pose_results = None
        self.data_queue = data_queue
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
        self.act = {
            'action': 'unknown',
            'move': 'unknown',
            'jumping': False,
            'torso_angle': 0,
            'knee_angle': 0,
            'ankle_speed_y': 0
        }
        threading.Thread(target=self.update_act, args=(), daemon=True).start()

    def update_act(self):
        while True:
            if not self.data_queue.empty():
                da = self.data_queue.get()
                self.act = da[0]
                self.current_pose_results = da[1]
