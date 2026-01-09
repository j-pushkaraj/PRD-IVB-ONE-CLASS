# import cv2
# import numpy as np

# def object_present(frame, threshold=25_000):
#     gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
#     blur = cv2.GaussianBlur(gray, (21, 21), 0)

#     if not hasattr(object_present, "prev"):
#         object_present.prev = blur
#         return False

#     diff = cv2.absdiff(object_present.prev, blur)
#     object_present.prev = blur

#     motion = np.sum(diff)
#     return motion > threshold



import random

def object_present():
    return random.random() > 0.7
