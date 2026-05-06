from ultralytics import YOLO
import cv2

model = YOLO("yolov8n.pt")

img = cv2.imread("test.jpg")  # use any image with a person
results = model(img)

results[0].show()