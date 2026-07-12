# Implementation Guide

**Product Name:** MediScript AI  
**Document Version:** 1.0  
**Status:** Final  
**Date:** July 2026  

---

## 1. Setup & Installation

The implementation requires a modern Python environment for the backend and Node.js for the frontend. 

### 1.1 Backend Setup
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows use `venv\Scripts\activate`
pip install -r requirements.txt
```
*(Dependencies: fastapi, uvicorn, opencv-python, paddleocr, paddlepaddle, rapidfuzz, python-multipart, fpdf2, numpy)*

### 1.2 Frontend Setup
```bash
cd frontend
npm install
```

---

## 2. Running the Application

### 2.1 Start the FastAPI Server
The backend MUST be started from the `backend/` directory to ensure relative paths to the database files resolve correctly.
```bash
cd backend
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```
*The OpenAPI interactive documentation will be available at `http://localhost:8000/docs`.*

### 2.2 Start the React Dashboard
```bash
cd frontend
npm run dev
```
*The dashboard will be available at `http://localhost:5173`.*

---

## 3. Core Implementation Details

### 3.1 Document Detection (`backend/cv/document_detection.py`)
The document detection algorithm isolates the physical prescription paper from the background:
1.  **Resizing & Filtering:** The image is downscaled to a fixed height (500px) to speed up contour processing. It is converted to grayscale and blurred using a `5x5` Gaussian kernel to remove high-frequency noise.
2.  **Edge Detection:** `cv2.Canny` is applied with thresholds `(75, 200)` to detect sharp gradients.
3.  **Contour Approximation:** `cv2.findContours` retrieves the largest polygons. We iterate through them, applying `cv2.approxPolyDP` (2% epsilon). If a polygon has exactly 4 points, it is classified as the document screen.
4.  **Perspective Warp:** The 4 points are ordered (top-left, top-right, bottom-right, bottom-left), and `cv2.getPerspectiveTransform` is applied to flatten the document.

### 3.2 Preprocessing (`backend/cv/preprocessing.py`)
1.  **CLAHE:** Contrast Limited Adaptive Histogram Equalization is applied using a `8x8` tile grid and a `2.0` clip limit. This prevents amplification of noise in uniformly illuminated areas while balancing shadows.
2.  **Segmentation:** The image is sliced horizontally using numpy array indexing. The top 20% is assigned as the Header, 20%-80% as the Body, and 80%-100% as the Footer.

### 3.3 OCR Integration (`backend/ocr/paddle_extraction.py`)
*   **Global Instantiation:** The PaddleOCR object is instantiated globally: `paddle_reader = PaddleOCR(use_angle_cls=True, lang='en')`. This is a critical implementation detail that prevents a 3-second cold-start penalty on every API request.
*   **Pipeline Invocation:** The instantiation explicitly triggers PaddleOCR to load its official pretrained checkpoints in a specific order: `en_PP-OCRv3_det_infer` for bounding box detection, `ch_ppocr_mobile_v2.0_cls_infer` for 180-degree angle classification on cropped regions, and `en_PP-OCRv4_rec_infer` for SVTR_LCNet text recognition.
*   **Data Sanitization:** The outputs from PaddleOCR contain NumPy primitives (e.g., `numpy.int32`). These are explicitly cast to Python `int` to prevent `FastAPI/pydantic` JSON serialization failures during the HTTP response.

### 3.4 RapidFuzz Validation (`backend/medical_engine/knowledge_base_service.py`)
*   **Fuzzy Matching:** We utilize `rapidfuzz.process.extractOne` utilizing the `fuzz.ratio` scorer. This compares the extracted OCR string against the in-memory arrays parsed from `medical_knowledge_base.json` (canonical formulary) and `medical_entities.json` (aliases).
*   **Normalization:** The output from `extractOne` is a tuple `(Match, Score, Index)`. The score (0-100) is normalized to a floating-point value (0.0-1.0) before being passed to the Confidence Engine.

---

## 4. Error Handling & Fallbacks

1.  **Contour Failure Fallback:** If `document_detection.py` cannot find a suitable 4-point contour (e.g., the prescription fills the entire frame with no visible edges), the function silently returns the original unwarped image to prevent a total pipeline crash.
2.  **Segmentation Fallback:** If Region Segmentation yields zero usable text, `main.py` is configured to use `process_full_image_ocr` to scan the unsegmented enhanced image as a final safety net.
3.  **Missing Drug Database:** The implementation utilizes a `try-except FileNotFoundError` block when loading `medical_knowledge_base.json`. If the file is missing or corrupted, the system falls back to a minimal hardcoded array of drugs (Paracetamol, Amoxicillin, Ibuprofen) to guarantee the API continues to function during live demos.
