# d38_1_car.py
# 1단계 : 기본 모델로 사진 속 자동차를 찾는다.
import os
import cv2
from ultralytics import YOLO

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)

PHOTO = "sample_photos/cham4.jpeg"

photo_model = YOLO("my_best.pt")

result = photo_model(PHOTO)[0]

picture = result.plot()

cv2.imwrite("result_cham.jpg", picture)
cv2.imshow("result", picture)
cv2.waitKey(0)
