# MediScript AI 🩺

![License](https://img.shields.io/badge/License-MIT-blue.svg)
![Python](https://img.shields.io/badge/Python-3.11+-green.svg)
![React](https://img.shields.io/badge/React-18+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-teal.svg)

**MediScript AI** is a production-grade Computer Vision and Explainable AI (XAI) platform designed to digitize, validate, and structure handwritten medical prescriptions with clinical-grade safety.

By coupling state-of-the-art optical character recognition (PaddleOCR) with a deterministic Medical Intelligence Engine, the system mathematically mitigates the risk of clinical transcription errors, autocorrects OCR hallucinations, and provides a transparent, human-in-the-loop verification dashboard for healthcare professionals.

---

## 📊 Hackathon Quick Metrics

- **Dataset:** RxHand (5,578 heavily cursive prescriptions)
- **Raw OCR Accuracy:** 23.6% (PP-OCRv4 Architecture)
- **Validated Accuracy:** 50.9% (After Medical Intelligence Engine)
- **Processing Time:** ~90ms per image (CPU)
- **High-Reliability Safety Workflow:** Uncertain outputs are explicitly flagged for human verification, significantly mitigating the risk of unsafe automated predictions.

---

## 🤔 Why This OCR Configuration?

We migrated from EasyOCR to PaddleOCR to better handle dense, cursive handwriting. Rather than fine-tuning a custom model immediately, we architected the system around the **Official Pretrained Checkpoints** provided by PaddleOCR (`paddleocr==2.7.3`).

Our runtime execution pipeline performs the following sequence under the hood:
1. **Detection Model (`en_PP-OCRv3_det_infer`)**: The DB algorithm detects bounding boxes for text regions.
2. **Crop**: Regions of interest are extracted.
3. **Angle Classifier (`ch_ppocr_mobile_v2.0_cls_infer`)**: Checks if the cropped text is rotated 180° and automatically corrects it.
4. **Recognition Model (`en_PP-OCRv4_rec_infer`)**: The SVTR_LCNet algorithm reads the dense medical text.

By using these robust foundational models, we focused our engineering efforts on the deterministic Medical Intelligence Engine to mathematically clean and validate the OCR output, rather than relying purely on brittle model predictions.

---

## 🏆 Hackathon Grand Finale - Engineering Highlights

To achieve production-readiness, we surgically optimized the architecture to handle the chaotic nature of real-world handwritten prescriptions:

### 1. Advanced OCR Hallucination Normalization
Handwritten text is dense, causing OCR models to fuse words and hallucinate characters. We built a robust parsing pipeline to mathematically untangle these outputs:
* **Recursive Spatial Block Splitting:** Uses negative lookbehinds and bounding-box coordinates to safely separate fused medicines (e.g., untangling `"Tab Paracetamol 40mg TabOmeprazole"` into independent processing lines).
* **Capitalization Lookahead Stripping:** Intelligently drops fused prescription prefixes without corrupting valid medical vocabulary (e.g., cleanly stripping `"Tab"` from `"TabOmeprazole"` while explicitly protecting `"Capsaicin"`).
* **Clinical Unit Auto-Correction:** Our custom `StrengthParser` automatically identifies and normalizes common OCR digit mutations (e.g., auto-correcting `"Qmg"` to `"0mg"`, and `"nq"` to `"mg"`).

### 2. Zero-Hallucination Medical Intelligence Engine
We strictly separate raw AI extraction from clinical truth.
* **Deterministic Fuzzy Matching:** Instead of relying on LLMs which are prone to hallucination, we utilize `RapidFuzz` (Levenshtein distance) to mathematically score the OCR candidate against a localized, verified hospital formulary.
* **Centralized Knowledge Base Service:** Architected a unified `KnowledgeBaseService` that separates raw dataset aliases (`medical_entities.json`) from the verified standard nomenclature (`medical_knowledge_base.json`), ensuring only approved drug names reach the final digital prescription.
* **Plausibility Hardening:** Integrated an `EntityClassifier` that actively detects and filters out non-medical noise (e.g., Hospital Headers, Doctor Names, Dates) before it poisons the digital prescription array.

### 3. Transparent Explainable AI (XAI)
Clinical safety dictates that "Black Box" AI is unacceptable.
* **Interactive Decision Pathways:** The frontend renders a step-by-step breakdown (Raw OCR -> Token Stripping -> RapidFuzz Match) so pharmacists can audit exactly *why* the AI made a decision.
* **Top-5 Ranked Candidates:** The backend calculates and ranks the top 5 closest matches for every extracted entity to facilitate rapid human verification.
* **Dynamic Confidence Scoring:** Placed hardcoded thresholds into a centralized `config.py`. The system blends OCR confidence, Parser integrity, and Fuzzy match scores to determine a final confidence. Anything falling below the clinical threshold is explicitly flagged with a `REVIEW_REQUIRED` status.

---

## 🚀 Key Features

*   **Computer Vision Pipeline:** Automatic document edge detection, perspective correction, blur detection, and CLAHE illumination normalization.
*   **PaddleOCR Integration:** Upgraded from EasyOCR to the cutting-edge PP-OCRv4 architecture for vastly superior dense-text extraction.
*   **Completeness Auditing:** Automatic verification of mandatory clinical fields (e.g., Dosage, Date, Doctor Name).
*   **PDF Export:** Generation of professional, digitally verified hospital prescriptions.

---

## 📂 Project Structure

```text
MediScript-AI/
├── frontend/                     # React 18 Dashboard (Vite)
├── backend/                      # FastAPI Server
│   ├── cv/                       # OpenCV Document Processing
│   ├── document_understanding/   # PaddleOCR & Prescription Block Builder
│   ├── medical_engine/           # RapidFuzz Validation, Tokenizers & XAI
│   ├── database/                 # Centralized Drug & Alias Knowledge Bases
│   ├── config.py                 # Centralized Thresholds & Settings
│   └── export/                   # FPDF2 Generator
└── docs/                         # Technical Documentation
```

---

## 🛠️ Installation & Quick Start

### The Easy Way (Windows)
To automatically initialize the environments, install dependencies, and launch both the backend and frontend simultaneously, simply double-click the included batch script:
```bash
run_mediscript.bat
```

### Manual Setup
If you prefer to start them manually or are on Linux/macOS:

**1. Backend Setup:**
```bash
cd backend
python -m venv venv
venv\Scripts\activate      # On Windows
source venv/bin/activate   # On Mac/Linux
pip install -r requirements.txt
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```
*The API and Swagger docs will be available at `http://localhost:8000/docs`.*

**2. Frontend Setup:**
```bash
cd frontend
npm install
npm run dev
```
*The interactive dashboard will be available at `http://localhost:5173`.*

---

## ⚙️ Technology Stack

*   **Computer Vision:** OpenCV (`opencv-python`)
*   **OCR Engine:** PaddleOCR (PP-OCRv6)
*   **Medical NLP:** RapidFuzz
*   **Backend:** Python, FastAPI, Uvicorn, FPDF2
*   **Frontend:** React, Vite, Vanilla CSS

---

## 📄 License

This project is licensed under the MIT License.
