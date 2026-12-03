import csv
import time
import cv2
from ultralytics import YOLO

URL = "http://192.168.1.197:8080/video"
model = YOLO("yolo26n-pose.pt")

def save_event(raised):
    with open("events.csv", "a", newline="", encoding="utf-8-sig") as f:
        csv.writer(f).writerow([time.strftime("%H:%M:%S"), "cam1", raised])

def one_hand(raised):
    pass

def two_hand(raised):
    pass

before = False
cap = cv2.VideoCapture(URL)
while True:
    success, frame = cap.read()
    if not success:
        break
    result = model.predict(frame, conf=0.25, verbose=False)[0]
    raised = False
    if len(result.keypoints.xy) > 0:
        p = result.keypoints.xy[0]
        c = result.keypoints.conf[0]
        left_up = c[9] > 0.2 and p[9][1] < p[5][1]
        right_up = c[10] > 0.2 and p[10][1] < p[6][1]
        raised = bool(left_up or right_up)

    if raised != before:
        save_event(raised)
        print("손 듦" if raised else "손 내림")
        before = raised
    cv2.imshow("D45", result.plot())
    if cv2.waitKey(1) == 27:
        break

cap.release()
cv2.destroyAllWindows()
