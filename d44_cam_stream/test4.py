"""웹캠 포즈 인식으로 청기와 백기를 드는 동작을 표시합니다.

기본 설정은 화면 기준 왼손=청기, 오른손=백기입니다.
"""

import csv
import time

import cv2
from ultralytics import YOLO


URL = "http://192.168.1.223/stream"
MODEL_FILE = "yolo26n-pose.pt"
CONFIDENCE = 0.25
KEYPOINT_CONFIDENCE = 0.5
EVENT_FILE = "events.csv"


def load_model(model_file):
    """포즈 인식 모델을 불러옵니다."""
    return YOLO(model_file)


def open_camera(url):
    """카메라 영상 연결을 엽니다."""
    camera = cv2.VideoCapture(url)
    if not camera.isOpened():
        raise RuntimeError(f"카메라에 연결할 수 없습니다: {url}")
    return camera


def predict_pose(model, frame):
    """영상 한 장에서 사람의 자세를 인식합니다."""
    return model.predict(frame, conf=CONFIDENCE, verbose=False)[0]


def get_hand_status(result):
    """손목이 어깨보다 위에 있는지 (왼손, 오른손) 순서로 반환합니다."""
    if len(result.keypoints.xy) == 0:
        return False, False

    points = result.keypoints.xy[0]
    scores = result.keypoints.conf[0]

    # COCO 포즈 점 번호: 왼쪽 어깨/손목 5/9, 오른쪽 어깨/손목 6/10
    left_up = scores[9] >= KEYPOINT_CONFIDENCE and points[9][1] < points[5][1]
    right_up = scores[10] >= KEYPOINT_CONFIDENCE and points[10][1] < points[6][1]
    return bool(left_up), bool(right_up)


def one_hand(left_up, right_up):
    """한 손만 들었을 때 드는 깃발 이름을 반환합니다."""
    if left_up and not right_up:
        return "청기"
    if right_up and not left_up:
        return "백기"
    return None


def two_hand(left_up, right_up):
    """양손을 들었을 때의 상태를 반환합니다."""
    return "청기 + 백기" if left_up and right_up else None


def get_flag_state(left_up, right_up):
    """현재 든 깃발 상태를 읽기 쉬운 문장으로 만듭니다."""
    if left_up and right_up:
        return two_hand(left_up, right_up)
    if left_up or right_up:
        return one_hand(left_up, right_up)
    return "모두 내림"


def save_event(state):
    """깃발 상태가 바뀔 때 시간과 상태를 CSV 파일에 기록합니다."""
    with open(EVENT_FILE, "a", newline="", encoding="utf-8-sig") as file:
        csv.writer(file).writerow([time.strftime("%H:%M:%S"), "cam1", state])


def show_result(result, state):
    """인식 화면에 현재 깃발 상태를 표시하고 종료 키를 확인합니다."""
    image = result.plot()
    cv2.putText(
        image,
        state,
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 255, 255),
        2,
    )
    cv2.imshow("청기 백기", image)
    return cv2.waitKey(1) == 27  # ESC 키


def main():
    """모델과 카메라를 준비하고 깃발 동작을 계속 인식합니다."""
    model = load_model(MODEL_FILE)
    camera = open_camera(URL)
    previous_state = None

    try:
        while True:
            success, frame = camera.read()
            if not success:
                print("카메라 영상을 읽을 수 없습니다.")
                break

            result = predict_pose(model, frame)
            left_up, right_up = get_hand_status(result)
            state = get_flag_state(left_up, right_up)

            if state != previous_state:
                print(state)
                save_event(state)
                previous_state = state

            if show_result(result, state):
                break
    finally:
        camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
