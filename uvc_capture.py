import cv2
import time
import sys
import os
import logging
from logging.handlers import TimedRotatingFileHandler

# =========================
# CONFIGURATION
# =========================

UVC_INDEX = 0
CAPTURE_COUNT = 3
UVC_INITIAL_DELAY = 5.0
UVC_INTERVAL = 0.5
SAVE_DIRECTORY = "captures"
LOG_DIRECTORY = "logs"

os.makedirs(LOG_DIRECTORY, exist_ok=True)

log_file = os.path.join(
    LOG_DIRECTORY,
    "uvc_capture.log"
)

logger = logging.getLogger("uvc_capture")
logger.setLevel(logging.INFO)
logger.handlers.clear()

formatter = logging.Formatter(
    "%(asctime)s | %(levelname)s | %(message)s"
)

file_handler = TimedRotatingFileHandler(
    filename=log_file,
    when="H",          # Hourly rotation
    interval=1,        # Every 1 hour
    backupCount=24,    # Keep last 24 log files
    encoding="utf-8"
)
file_handler.setFormatter(formatter)

logger.addHandler(file_handler)

# Optional: also print to terminal
console_handler = logging.StreamHandler()

console_handler.setFormatter(formatter)

logger.addHandler(console_handler)


class UVCCapture:

    def __init__(self, camera_id=1, uvc_index=0):

        self.camera_id = camera_id
        self.uvc_index = uvc_index

    def open_camera(self):

        cap = cv2.VideoCapture(
            self.uvc_index,
            cv2.CAP_DSHOW
        )

        if not cap.isOpened():

            message = (
                f"Unable to open UVC camera "
                f"{self.uvc_index}"
            )

            logger.error(message)

            raise Exception(message)

        return cap


    def apply_camera_settings(self, cap):

        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 2560)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1440)

        if sys.platform == "win32":
            cap.set(cv2.CAP_PROP_AUTO_EXPOSURE, 0.25)
            cap.set(cv2.CAP_PROP_EXPOSURE, -7)
            cap.set(cv2.CAP_PROP_AUTOFOCUS, 0)
            time.sleep(0.5)
            cap.set(cv2.CAP_PROP_FOCUS, 20)
            cap.set(cv2.CAP_PROP_AUTO_WB, 0)
            cap.set(cv2.CAP_PROP_WB_TEMPERATURE, 4500)
            cap.set(cv2.CAP_PROP_GAIN, 0)
            cap.set(cv2.CAP_PROP_APERTURE, 4)

    def get_camera_diagnosis(self):

        cap = self.open_camera()
        try:
            self.apply_camera_settings(cap)
            diagnosis = {
                "exposure": float(cap.get(cv2.CAP_PROP_EXPOSURE)),
                "gain": float(cap.get(cv2.CAP_PROP_GAIN)),
                "focus": float(cap.get(cv2.CAP_PROP_FOCUS)),
                "aperture": float(cap.get(cv2.CAP_PROP_APERTURE)),
                "auto_focus": float(cap.get(cv2.CAP_PROP_AUTOFOCUS)),
                "frame_width": int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
                "frame_height": int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
                "white_balance": float(cap.get(cv2.CAP_PROP_WB_TEMPERATURE))
            }
            return diagnosis
        finally:
            cap.release()

    def capture_uvc(self, count=3):

        cap = self.open_camera()
        try:
            self.apply_camera_settings(cap)
            raw_frames = []
            start_time = time.time()
            for i in range(count):
                target_time = (
                    start_time
                    + UVC_INITIAL_DELAY
                    + (i * UVC_INTERVAL)
                )

                while time.time() < target_time:

                    cap.grab()

                    time.sleep(0.005)

                ret, frame = cap.read()

                if ret:

                    timestamp = int(time.time() * 1000)

                    raw_frames.append((frame, timestamp))

                    filename = (
                        f"{SAVE_DIRECTORY}/"
                        f"capture_{i+1}_{timestamp}.jpg"
                    )

                    cv2.imwrite(filename, frame)

                    logger.info(
                        f"[CAM {self.camera_id}] "
                        f"Saved -> {filename}"
                    )

                else:

                    logger.warning(
                        f"[CAM {self.camera_id}] "
                        f"Failed frame {i+1}"
                    )

            return raw_frames

        finally:

            cap.release()

            logger.info("Camera released")


if __name__ == "__main__":

    os.makedirs(SAVE_DIRECTORY, exist_ok=True)

    camera = UVCCapture(
        camera_id=1,
        uvc_index=UVC_INDEX
    )

    log = print(camera.get_camera_diagnosis())
    logger.info(log)

    frames = camera.capture_uvc(
        count=CAPTURE_COUNT
    )

    print(f"Captured {len(frames)} frames")