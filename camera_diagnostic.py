import cv2
import time

cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

time.sleep(2)

props = {
    "FOCUS": cv2.CAP_PROP_FOCUS,
    "AUTOFOCUS": cv2.CAP_PROP_AUTOFOCUS,
    "EXPOSURE": cv2.CAP_PROP_EXPOSURE,
    "GAIN": cv2.CAP_PROP_GAIN,
}

# Try setting values
cap.set(cv2.CAP_PROP_AUTOFOCUS, 0)
cap.set(cv2.CAP_PROP_FOCUS, 20)
cap.set(cv2.CAP_PROP_EXPOSURE, -5)

time.sleep(1)

for name, prop in props.items():
    value = cap.get(prop)
    print(name, value)