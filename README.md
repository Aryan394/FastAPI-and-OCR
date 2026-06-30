# FastAPI OCR Service with UVC Camera Integration

A high-performance OCR API built with **FastAPI**, **PaddleOCR**, and **OpenCV** that extracts text from images, validates OCR regions using configurable boundaries, and integrates with **UVC (USB Video Class) cameras** for image acquisition and diagnostics.

The project is designed for document-processing workflows where OCR accuracy, configurable validation, and camera integration are equally important.

---

## Features

* OCR using **PaddleOCR PP-OCRv5**
* FastAPI-based REST APIs
* Upload images and extract recognized text
* Boundary-based validation of OCR detections
* English text validation using configurable regular expressions
* Generate normalized OCR reference templates
* UVC camera diagnostics
* Configurable camera settings (focus, exposure, gain, white balance)
* Automatic logging with hourly log rotation
* JSON-based configuration
* CORS enabled for frontend integration

---

## Tech Stack

* Python
* FastAPI
* PaddleOCR
* OpenCV
* Uvicorn

---

## Project Structure

```text
.
├── app.py                     # FastAPI application
├── ocr_service.py             # OCR processing service
├── uvc_capture.py             # UVC camera implementation
├── camera_diagnostic.py       # Camera diagnostics utility
├── config.py                  # Configuration loader
├── config.json                # Application configuration
├── run_server.py              # Server startup script
├── requirements.txt
└── uploads/
```

---

## How it Works

### OCR Pipeline

1. User uploads an image.
2. Image is temporarily stored.
3. PaddleOCR detects text and bounding boxes.
4. Bounding boxes are normalized.
5. Each detected region is checked against configurable boundaries.
6. English text validation is performed using regex.
7. Valid and invalid detections are separated.
8. Annotated image information is returned to the client.

---

### Reference Template Generation

The project can generate OCR reference templates from an image.

Each detected text element contains:

* Recognized text
* Confidence score
* Normalized bounding box coordinates

These templates can later be used for document validation or comparison.

---

### UVC Camera Module

The project includes native UVC camera support using OpenCV.

Features include:

* Camera initialization
* Resolution configuration
* Manual exposure control
* Focus adjustment
* White balance configuration
* Gain control
* Capture multiple frames
* Camera diagnostics
* Image persistence
* Rotating log files

This makes the project suitable for industrial inspection systems and automated image capture workflows.

---

## API Endpoints

### POST `/extract-text`

Extract text from an uploaded image.

Returns:

* Extracted text lines
* Invalid OCR regions
* Complete text
* Processed image information

---

### POST `/generate-reference-template`

Creates a JSON template containing normalized OCR coordinates for every detected text region.

Useful for:

* Template matching
* Fixed-layout document validation
* OCR comparison pipelines

---

### GET `/GetCameraDiagnosis`

Returns current UVC camera settings including:

* Exposure
* Focus
* Gain
* Resolution
* White Balance
* Autofocus status

---

## Configuration

Application behaviour is controlled through `config.json`.

Configuration includes:

* Upload directory
* OCR device (CPU/GPU)
* OCR validation boundary
* English validation regex
* Camera index
* Capture settings
* Focus
* Exposure
* Gain
* White balance
* Image resolution

No code changes are required to modify runtime behaviour.

---

## Installation

Clone the repository

```bash
git clone https://github.com/Aryan394/FastAPI-and-OCR.git
```

Install dependencies

```bash
pip install -r requirements.txt
```

---

## Running the Application

```bash
python run_server.py
```

or

```bash
uvicorn app:app --reload
```

The API will be available at:

```
http://localhost:8000
```

Interactive documentation:

```
http://localhost:8000/docs
```

---

## Example Workflow

```text
Upload Image
        │
        ▼
FastAPI Endpoint
        │
        ▼
PaddleOCR Detection
        │
        ▼
Boundary Validation
        │
        ▼
English Text Validation
        │
        ▼
JSON Response
```

---

## Future Improvements

* Async OCR processing
* Batch image processing
* Docker support
* Authentication and API keys
* OCR confidence filtering
* Multi-language OCR
* Camera streaming endpoint
* Document template comparison API
* Automated unit and integration tests

---

## Use Cases

* Manufacturing inspection
* Label verification
* Document digitization
* Invoice processing
* OCR-based automation
* Fixed-layout form validation
* Camera-assisted OCR systems

---

## License

This project is available under the MIT License.
