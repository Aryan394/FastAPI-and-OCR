import os
import re
import cv2

from paddleocr import PaddleOCR

from config import (
    BOUNDARY,
    ENGLISH_REGEX,
    UPLOAD_DIR,
    OCR_DEVICE
)


class OCRService:

    def __init__(self):

        self.ocr = PaddleOCR(
            text_recognition_model_name="PP-OCRv5_mobile_rec",
            text_detection_model_name="PP-OCRv5_mobile_det",
            use_textline_orientation=False,
            use_doc_orientation_classify=False,
            use_doc_unwarping=False,
            device=OCR_DEVICE,
            enable_mkldnn=False
        )

    def is_english_text(self, text: str) -> bool:

        return bool(
            re.fullmatch(
                ENGLISH_REGEX,
                text.strip()
            )
        )

    def get_bbox(self, poly):

        xs = [int(p[0]) for p in poly]
        ys = [int(p[1]) for p in poly]

        return {
            "xmin": int(min(xs)),
            "ymin": int(min(ys)),
            "xmax": int(max(xs)),
            "ymax": int(max(ys))
        }

    def normalize_bbox(self, bbox, width, height):

        return {
            "xmin": round(bbox["xmin"] / width, 4),
            "ymin": round(bbox["ymin"] / height, 4),
            "xmax": round(bbox["xmax"] / width, 4),
            "ymax": round(bbox["ymax"] / height,4)
        }

    def is_inside_boundary(self, normalized_bbox):

        return (
            normalized_bbox["xmin"] >= BOUNDARY["xmin"] and
            normalized_bbox["ymin"] >= BOUNDARY["ymin"] and
            normalized_bbox["xmax"] <= BOUNDARY["xmax"] and
            normalized_bbox["ymax"] <= BOUNDARY["ymax"]
        )

    def denormalize_boundary(self, width, height):

        return {
            "xmin": int(
                BOUNDARY["xmin"] * width
            ),

            "ymin": int(
                BOUNDARY["ymin"] * height
            ),

            "xmax": int(
                BOUNDARY["xmax"] * width
            ),

            "ymax": int(
                BOUNDARY["ymax"] * height
            )
        }

    def draw_bbox( self, img, bbox,  color, text ):

        x1 = int(bbox["xmin"])
        y1 = int(bbox["ymin"])
        x2 = int(bbox["xmax"])
        y2 = int(bbox["ymax"])

        cv2.rectangle( img, (x1, y1), (x2, y2), color, 2)  

        cv2.putText( img, str(text), (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

    def draw_boundary( self, img, width, height):

        boundary = self.denormalize_boundary(
            width,
            height
        )

        cv2.rectangle(img, (boundary["xmin"], boundary["ymin"]),
            (
                boundary["xmax"],
                boundary["ymax"]
            ),
            (255, 0, 0),3
        )

    def process_image(self, image_path: str):

        img = cv2.imread(image_path)
        if img is None:
            raise ValueError("Invalid image")
        
        height, width = img.shape[:2]
        result = self.ocr.predict(img)

        if not result or len(result) == 0:
            return {
                "text_lines": [],
                "invalid_boxes": [],
                "full_text": "",
                "processed_image": None
            }

        page = result[0]
        texts = page.get("rec_texts", [])
        polys = page.get("rec_polys", [])
        scores = page.get("rec_scores", [])
        valid_lines = []
        invalid_boxes = []

        # Draw normalized boundary
        self.draw_boundary(
            img,
            width,
            height
        )

        for text, poly, score in zip(
            texts,
            polys,
            scores
        ):

            text = str(text).strip()
            bbox = self.get_bbox(poly)
            normalized_bbox = self.normalize_bbox(
                bbox,
                width,
                height
            )
            is_english = self.is_english_text(text)
            inside_boundary = self.is_inside_boundary(
                normalized_bbox
            )
            item = {
                "text": text,
                "confidence": round(
                    float(score) * 100,
                    2
                ),
                "bbox": normalized_bbox,
                "is_english": bool(is_english),
                "inside_boundary": bool(
                    inside_boundary
                )
            }

            if is_english and inside_boundary:
                valid_lines.append(item)
                # GREEN BOX = VALID
                self.draw_bbox(
                    img,
                    bbox,
                    (0, 255, 0),
                    text
                )

            else:
                invalid_boxes.append(item)
                # RED BOX = INVALID
                self.draw_bbox(
                    img,
                    bbox,
                    (0, 0, 255),
                    text
                )

        valid_lines = sorted(
            valid_lines,
            key=lambda x: x["bbox"]["ymin"]
        )

        filename = os.path.basename(
            image_path
        )

        name, ext = os.path.splitext(
            filename
        )

        processed_filename = (
            f"{name}_processed{ext}"
        )

        processed_path = os.path.join(
            UPLOAD_DIR,
            processed_filename
        )

        cv2.imwrite(
            processed_path,
            img
        )

        return {
            "text_lines": valid_lines,
            "invalid_boxes": invalid_boxes,
            "full_text": "\n".join(
                [
                    x["text"]
                    for x in valid_lines
                ]
            ),

            "processed_image": processed_path
        }