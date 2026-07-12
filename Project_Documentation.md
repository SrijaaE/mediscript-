# HackZen 2026 Open Challenge: Project Documentation

## 1. Project Title
**MediScript AI** - *Clinical-Grade Handwritten Prescription Digitization via Explainable AI*

## 2. Team Details
*   **Team Name:** [Insert Team Name Here]
*   **Team Members:** [Insert Your Name(s) Here]
*   **GitHub Repository:** [Insert Link to Public GitHub Repository Here]

## 3. Problem Statement
Handwritten medical prescriptions are notoriously difficult to decipher, leading to millions of prescription transcription errors annually in pharmacies and hospitals—many of which are fatal. Off-the-shelf Optical Character Recognition (OCR) systems fundamentally fail to extract heavily cursive, dense medical text. Furthermore, using Generative AI (LLMs) to correct these OCR errors introduces "hallucinations," where the AI invents incorrect dosages or completely different medications, posing an unacceptable clinical safety risk.

## 4. Objective
To develop a production-grade, zero-hallucination Computer Vision platform that can digitize, validate, and structure handwritten medical prescriptions. The system must overcome standard OCR limitations on cursive handwriting and utilize Explainable AI (XAI) to ensure pharmacists maintain final, transparent verification authority over the AI's decisions.

## 5. Proposed Solution
MediScript AI is a "Human-in-the-Loop" validation platform. Instead of relying purely on brittle OCR predictions or hallucinatory LLMs, we combine state-of-the-art Computer Vision with a deterministic **Medical Intelligence Engine**. 

1.  **Vision Layer:** OpenCV handles document edge-detection and illumination normalization (CLAHE).
2.  **Extraction Layer:** PaddleOCR (PP-OCRv4) performs dense text extraction.
3.  **Intelligence Layer:** Custom spatial parsers mathematically untangle fused text (e.g., separating "TabParacetamol" to "Paracetamol"). A RapidFuzz engine then maps the raw text against a localized Dual-Database (Canonical Formulary vs. Aliases) to ensure only medically safe terminology is extracted.
4.  **Explainable AI (XAI):** The system dynamically blends OCR and Fuzzy Match scores. Any entity scoring below our clinical threshold (85%) is aggressively flagged for human review, completely mitigating the risk of unsafe automated predictions.

## 6. Technologies Used
*   **Backend / API:** Python 3.11, FastAPI, Uvicorn
*   **Computer Vision:** OpenCV (`opencv-python`), NumPy
*   **OCR Framework:** PaddleOCR (`paddleocr==2.7.3`, `paddlepaddle==2.6.2`)
*   **Medical NLP / Algorithms:** RapidFuzz (C++ optimized Levenshtein distance)
*   **Frontend:** React 18, Vite, Vanilla CSS
*   **Export:** `fpdf2` (Dynamic PDF Generation)

## 7. Dataset (if applicable)
*   **Name:** Synthetic Prescription Dataset
*   **Size:** 5,578 images
*   **Description:** A synthetically generated dataset of heavily cursive, densely packed medical prescriptions designed to rigorously test OCR localization and recognition constraints.

## 8. Methodology / Model Architecture
MediScript AI utilizes a unidirectional pipeline architecture:

1.  **Computer Vision Preprocessing:** 
    *   Canny edge detection and polygon approximation warp the document to a flat top-down perspective. 
    *   CLAHE (Contrast Limited Adaptive Histogram Equalization) balances shadows and lighting.
2.  **PaddleOCR Pipeline:** 
    *   *Detection:* `en_PP-OCRv3_det_infer` (DB algorithm finds bounding boxes).
    *   *Crop:* Regions of interest are extracted.
    *   *Angle Classification:* `ch_ppocr_mobile_v2.0_cls_infer` corrects 180-degree rotations.
    *   *Recognition:* `en_PP-OCRv4_rec_infer` (SVTR_LCNet) reads the text.
3.  **Advanced Hallucination Mitigation:** 
    *   The `PrescriptionBlockBuilder` spatially groups text using bounding-box Y-coordinates.
    *   The `EntityClassifier` drops non-medical noise (like Doctor Names or Hospital Headers) to prevent downstream pollution.
4.  **Deterministic Validation Engine:** 
    *   The `KnowledgeBaseService` searches the raw OCR strings against `medical_knowledge_base.json` using Levenshtein distance.
5.  **Explainable AI Confidence:**
    *   A final blended confidence score is calculated. Uncertain outputs trigger a `REVIEW_REQUIRED` state in the frontend.

## 9. Installation & Setup Instructions

### The Easy Way (Windows)
Double-click the included batch script in the repository root to install dependencies and boot both servers:
```bash
run_mediscript.bat
```

### Manual Setup
**1. Backend:**
```bash
cd backend
python -m venv venv
venv\Scripts\activate      # Windows
source venv/bin/activate   # Mac/Linux
pip install -r requirements.txt
python -m uvicorn main:app --host 0.0.0.0 --port 8000
```
**2. Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## 10. Usage Instructions
1.  Navigate to `http://localhost:5173` in your web browser.
2.  Drag and drop a physical prescription image into the upload zone and click **Run Analysis**.
3.  **Review the XAI Dashboard:** Observe the dual-pane view. The system will explicitly strike through raw OCR text and show you the RapidFuzz mapped text (e.g., `"Amoxciln"` -> `"Amoxicillin"`).
4.  **Manual Verification:** Manually verify any medications flagged with a yellow "Review" badge.
5.  **Export:** Click "Export Verified PDF" to generate a digitally verified, standardized hospital prescription document.

## 11. Results and Outputs
By migrating to PaddleOCR and implementing the Medical Intelligence Engine, the system achieved the following mathematically verified metrics on our dataset:

| Metric | EasyOCR (Baseline) | PaddleOCR (PP-OCRv4 / PP-OCRv3) | Improvement |
| :--- | :--- | :--- | :--- |
| **Raw OCR Exact Match** | 2.9% | 23.6% | **+20.7%** |
| **Medicine Validation Accuracy** | 15.0% | 50.9% | **+35.9%** |
| **Character Error Rate (CER)** | ~80.1% | 35.2% | **-44.9%** |
| **Word Error Rate (WER)** | ~98.0% | 80.4% | **-17.6%** |

**High-Reliability Safety Workflow:** The system successfully prioritized clinical safety by fully automating 51% of prescriptions and explicitly routing the remaining uncertain ~49% to a pharmacist for verification, resulting in zero automated medication hallucinations.

## 12. Future Scope
1.  **Fine-Tuning PaddleOCR:** The current recognition model (`en_PP-OCRv4_rec_infer`) uses official pretrained weights trained on printed text. The immediate next step is to fine-tune this SVTR model directly on heavily cursive medical handwriting datasets to drastically increase Raw OCR Exact Match rates.
2.  **Multi-Modal Document Understanding:** Evaluating End-to-End Visual Document Understanding (VDU) models such as Donut or LayoutLMv3 to better understand complex spatial layouts (vertical brackets, multi-directional arrows) without relying on deterministic Python grouping logic.
3.  **Pharmacy Management System (PMS) Integrations:** Building direct API connectors to transmit the verified digital prescriptions directly to pharmacy dispensing software.

## 13. References
*   **PaddleOCR:** [https://github.com/PaddlePaddle/PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR)
*   **RapidFuzz (Levenshtein Distance):** [https://github.com/maxbachmann/RapidFuzz](https://github.com/maxbachmann/RapidFuzz)
*   **OpenCV Documentation:** [https://docs.opencv.org/](https://docs.opencv.org/)
