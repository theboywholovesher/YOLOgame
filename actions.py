import cv2
from ultralytics.models import YOLO
import multiprocessing
from settings import POSE_LOCK, YOLO_POSE_RESULTS, YOLO_fame


def get_action(data_queue):
    """异步获取动作数据并更新可视化"""
    global YOLO_POSE_RESULTS, YOLO_fame
    model = YOLO('yolov8n-pose.pt').half()
    cv = cv2.VideoCapture(0)  # 初始化摄像头
    step_count = 0
    while True:
        # 从摄像头获取帧
        step_count += 1
        if step_count % 2 == 0:
            continue
        ret, frame = cv.read()
        if not ret:
            print("无法获取摄像头帧")
            continue

        try:
            res = model(frame, verbose=False,device=0)
            with POSE_LOCK:
                # 只put一次数据，避免重复
                if not data_queue.full():
                    data_queue.put((res, frame))
                    data_queue.put((res, frame))
                    data_queue.put((res, frame))
        except Exception as e:
            print(f"姿态估计失败: {e}")
            continue
