import json


with open("config.json", "r") as f:

    config = json.load(f)


UPLOAD_DIR = config["upload_dir"]
BOUNDARY = config["boundary"]
ENGLISH_REGEX = config["english_regex"]
UVC_INDEX = config["camera"]["uvc_index"]
CAPTURE_COUNT = config["camera"]["capture_count"]
UVC_INITIAL_DELAY = config["camera"]["uvc_initial_delay"]
UVC_INTERVAL = config["camera"]["uvc_interval"]
SAVE_DIRECTORY = config["camera"]["save_directory"]
LOG_DIRECTORY = config["camera"]["log_directory"]
FRAME_WIDTH = config["camera"]["frame_width"]
FRAME_HEIGHT = config["camera"]["frame_height"]
FOCUS = config["camera"]["focus"]
EXPOSURE = config["camera"]["exposure"]
GAIN = config["camera"]["gain"]
WHITE_BALANCE = config["camera"]["white_balance"]
OCR_DEVICE = config["ocr"]["device"]