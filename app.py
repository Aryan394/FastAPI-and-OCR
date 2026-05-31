import os
import cv2, json
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from config import UPLOAD_DIR
from ocr_service import OCRService
from uvc_capture import UVCCapture


app = FastAPI(title="OCR API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

os.makedirs(UPLOAD_DIR, exist_ok=True)

ocr_service = OCRService()
camera_service = UVCCapture()

@app.post("/extract-text")
async def extract_text(file: UploadFile = File(...)):

    file_path = os.path.join(UPLOAD_DIR, file.filename)

    try:

        with open(file_path, "wb") as buffer:
            buffer.write(await file.read())

        result = ocr_service.process_image(file_path)

        return {
            "success": True,
            "text_lines": result["text_lines"],
            "invalid_boxes": result["invalid_boxes"],
            "full_text": result["full_text"],
            "processed_image": result["processed_image"]
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:

        if os.path.exists(file_path):
            os.remove(file_path)


@app.get("/GetCameraDiagnosis")
async def get_camera_diagnosis():

    try:

        diagnosis = camera_service.get_camera_diagnosis()

        return {
            "success": True,
            "camera_diagnosis": diagnosis
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@app.post("/generate-reference-template")
async def generate_reference_template(
    file: UploadFile = File(...)
):

    file_path = os.path.join(
        UPLOAD_DIR,
        file.filename
    )

    try:

        # Save uploaded image
        with open(file_path, "wb") as buffer:

            buffer.write(await file.read())

        img = cv2.imread(file_path)

        if img is None:

            raise HTTPException(
                status_code=400,
                detail="Invalid image"
            )

        height, width = img.shape[:2]

        result = ocr_service.ocr.predict(img)

        if not result or len(result) == 0:

            return {
                "success": False,
                "message": "No OCR text detected"
            }

        page = result[0]

        texts = page.get("rec_texts", [])

        polys = page.get("rec_polys", [])

        scores = page.get("rec_scores", [])

        template = []

        for text, poly, score in zip(
            texts,
            polys,
            scores
        ):

            text = str(text).strip()

            bbox = ocr_service.get_bbox(poly)

            normalized_bbox = {
                "xmin": round(
                    bbox["xmin"] / width,
                    4
                ),

                "ymin": round(
                    bbox["ymin"] / height,
                    4
                ),

                "xmax": round(
                    bbox["xmax"] / width,
                    4
                ),

                "ymax": round(
                    bbox["ymax"] / height,
                    4
                )
            }

            template.append({

                "text": text,

                "confidence": round(
                    float(score) * 100,
                    2
                ),

                "normalized_bbox": normalized_bbox
            })

        # Save template json
        template_filename = (
            os.path.splitext(file.filename)[0]
            + "_reference_template.json"
        )

        template_path = os.path.join(
            UPLOAD_DIR,
            template_filename
        )

        with open(template_path, "w") as f:

            json.dump(
                template,
                f,
                indent=4
            )

        return {

            "success": True,

            "reference_template_path": template_path,

            "reference_template": template
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:

        if os.path.exists(file_path):

            os.remove(file_path)