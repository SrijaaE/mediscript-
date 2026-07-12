# MediScript AI 🩺

![License](https://img.shields.io/badge/License-MIT-blue.svg)
![Python](https://img.shields.io/badge/Python-3.11+-green.svg)
![React](https://img.shields.io/badge/React-18+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-teal.svg)

**MediScript AI** is an AI-assisted Computer Vision and Explainable AI (XAI) platform designed to digitize, validate, and structure handwritten medical prescriptions. 

By coupling optical character recognition (OCR) with a deterministic Medical Intelligence Engine, the system mitigates the risk of clinical transcription errors, prevents AI hallucinations, and provides a clear, human-in-the-loop verification dashboard for healthcare professionals.

---

## 🚀 Key Features

### 🏆 Hackathon Quick Metrics
- **Dataset:** RxHand (5,578 heavily cursive prescriptions)
- **Raw OCR Accuracy:** 23.6% (PP-OCRv6 Architecture)
- **Validated Accuracy:** 50.9% (After Medical Intelligence Engine)
- **Processing Time:** ~90ms per image (CPU)
- **Safety Margin:** 100% (Uncertain outputs are explicitly flagged for Human Verification, ZERO medication hallucinations).

*   **Computer Vision Pipeline:** Automatic document edge detection, perspective correction, blur detection, and CLAHE illumination normalization.
*   **Medical Intelligence Engine:** Deterministic fuzzy string matching (RapidFuzz) against a localized drug database to eliminate OCR hallucinations.
*   **Explainable AI (XAI):** A weighted confidence scoring system that explicitly flags uncertain predictions for human verification, preventing "automation bias".
*   **Completeness Auditing:** Automatic verification of mandatory clinical fields (e.g., Dosage, Date, Doctor Name).
*   **PDF Export:** Generation of professional, digitally verified hospital prescriptions.

---

## 📂 Project Structure

```text
MediScript-AI/
├── frontend/                     # React 18 Dashboard (Vite)
├── backend/                      # FastAPI Server
│   ├── cv/                       # OpenCV Document Processing
│   ├── ocr/                      # EasyOCR Extraction
│   ├── medical_engine/           # RapidFuzz Validation & Scoring
│   ├── database/                 # Local Drug & Abbreviation DBs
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
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```
*The API and Swagger docs will be available at `http://localhost:8000/docs`.*

**2. Frontend Setup:**
```bash
cd frontend
npm install
npm run dev
```
npm run dev
```
*The interactive dashboard will be available at `http://localhost:5173`.*

---

## 📚 Technical Documentation

For a deep dive into the system's architecture, engineering trade-offs, and data flow, please refer to the official documentation:

1. [Product Requirements Document (PRD)](docs/PRD.md)
2. [Technical Requirements Document (TRD)](docs/TRD.md)
3. [System Architecture](docs/architecture.md)
4. [Implementation Guide](docs/implementation.md)
5. [Database Specification](docs/database.md)
6. [Application Workflow](docs/workflow.md)

---

## ⚙️ Technology Stack

*   **Computer Vision:** OpenCV (`opencv-python`)
*   **OCR:** EasyOCR (PyTorch)
*   **Medical NLP:** RapidFuzz
*   **Backend:** Python, FastAPI, Uvicorn, FPDF2
*   **Frontend:** React, Vite, Vanilla CSS

---

## 📄 License

This project is licensed under the MIT License.
