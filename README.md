<div align="center">
  <!-- 1. Hero Section -->
  <img src="docs/assets/logo.png" alt="MediScript AI Logo" width="120" height="120" />
  <h1>MediScript AI</h1>
  <p><strong>A Clinical Decision Intelligence Platform for Handwritten Prescriptions</strong></p>

  <p>
    <img src="https://img.shields.io/badge/Python-3.11+-blue.svg" alt="Python" />
    <img src="https://img.shields.io/badge/FastAPI-0.100+-teal.svg" alt="FastAPI" />
    <img src="https://img.shields.io/badge/React-18+-blue.svg" alt="React" />
    <img src="https://img.shields.io/badge/TailwindCSS-3.0-cyan.svg" alt="TailwindCSS" />
    <img src="https://img.shields.io/badge/Vite-5.0+-purple.svg" alt="Vite" />
    <img src="https://img.shields.io/badge/PaddleOCR-2.7.3-orange.svg" alt="PaddleOCR" />
    <img src="https://img.shields.io/badge/OpenCV-4.6.0-green.svg" alt="OpenCV" />
    <img src="https://img.shields.io/badge/RapidFuzz-3.0+-yellow.svg" alt="RapidFuzz" />
    <img src="https://img.shields.io/badge/License-MIT-lightgrey.svg" alt="License" />
  </p>
</div>

---

## 📸 Platform Overview
<!-- 2. Hero Screenshot -->
<details open>
<summary><strong>View Application Screenshots</strong></summary>

| Clinical Workspace | Engineering Command Center | Architecture Explorer |
|:---:|:---:|:---:|
| ![Workspace](docs/assets/screenshots/landing_page.png)<br>*Clinical Validation & PDF Export* | ![Command Center](docs/assets/screenshots/pipeline.png)<br>*Deep-dive Execution Metrics* | ![Architecture](docs/assets/screenshots/pdf_export.png)<br>*Interactive Deterministic Pipeline* |

</details>

---

## 📖 Introduction
<!-- 3. Introduction -->
Handwritten medical prescriptions represent a critical vulnerability in global healthcare systems. Illegible handwriting frequently leads to transcription errors, incorrect dosing, and adverse drug events. While general-purpose OCR models exist, they often fail catastrophically on dense, cursive medical terminology, hallucinating entirely incorrect drug names.

**MediScript AI** is a production-grade research prototype that bridges the gap between chaotic handwritten prescriptions and safe digital health records. It goes beyond simple OCR by utilizing a deterministic Medical Intelligence Engine backed by **OpenFDA** data. By treating OCR predictions not as absolute truth, but as mathematical probabilities that must be strictly validated against an established clinical Knowledge Base, MediScript AI ensures clinical safety through Explainable AI (XAI) and deterministic reasoning without relying on unpredictable LLM hallucinations.

---

## ✨ Features
<!-- 4. Features -->
MediScript AI separates feature components to ensure strict boundaries between raw extraction and clinical validation.

### 🧠 Artificial Intelligence & Computer Vision
- **Advanced Document Understanding:** Automatic edge detection, perspective transformation, and CLAHE illumination correction.
- **Dense Text Extraction:** Utilizes PaddleOCR PP-OCRv4 architecture fine-tuned for dense multilingual contexts.
- **Quality Assessment Gate:** ImageQualityAssessor rejects completely blurred or overexposed images before entering expensive OCR processing pipelines.

### ⚕️ Medical Intelligence
- **OpenFDA Knowledge Base (ETL):** A massive deterministic clinical dictionary generated from OpenFDA drug data, ensuring rigorous formulary compliance.
- **Prescription Block Builder (PBB):** Spatially aware recursive algorithm to reconstruct disconnected OCR bounding boxes into cohesive clinical blocks (Drug, Dose, Route, Frequency).
- **Fuzzy Lexical Normalization:** Utilizes Levenshtein distance (`RapidFuzz`) to map noisy OCR output to standard clinical terminology with case-insensitive, O(1) dictionary bypasses for known OCR errors.

### 🛡️ Clinical Safety & Dashboards
- **Explainable Reasoning Chains:** Interactive UI that visually maps the exact token stripping, spelling correction, and fuzzy matching path taken by the AI.
- **Premium Dashboards:** Custom-built React frontend using GlassCard aesthetics, Recharts for benchmark analytics, and Framer Motion for interactive pipeline visualizations (Command Center & Architecture Explorer).
- **Human-in-the-Loop Workflow:** Hardcoded confidence thresholds that immediately flag uncertain predictions with `REVIEW_REQUIRED`.

### 💻 System & Export
- **Reactive UI:** Fast, Vite-powered React dashboard tailored for clinical environments.
- **Secure Backend API:** FastAPI-driven backend ensuring rapid, asynchronous processing.
- **PDF Generation:** Clinically formatted PDF exports (via FPDF2) for immediate hospital integration.

---

## 🏗️ Architecture
<!-- 5. Architecture -->

### System Architecture
```mermaid
graph TD
    A[Prescription Image] -->|Upload| B(OpenCV Preprocessing & QA)
    B --> C(PaddleOCR Inference)
    C -->|Bounding Boxes + Text| D(Prescription Block Builder)
    D --> E(Medical Tokenizer & Parser)
    E --> F{Medical Engine}
    F <-->|Levenshtein Distance / Exact Match| G[(OpenFDA Knowledge Base)]
    F --> H(Confidence Engine)
    H --> I[Clinical Safety Layer]
    I -->|Verified/Review Needed| J[Digital Prescription Array]
    J --> K[PDF Export]
```

---

## ⚙️ Technology Stack
<!-- 6. Technology Stack -->

| Category | Technologies |
| :--- | :--- |
| **Frontend** | React 18, Vite, Tailwind CSS, Framer Motion, Recharts |
| **Backend** | Python 3.11, FastAPI, Uvicorn, Pydantic |
| **Computer Vision** | OpenCV (`opencv-python 4.6.0.66`), Numpy |
| **AI / OCR** | PaddleOCR 2.7.3, PaddlePaddle 2.6.2 |
| **NLP & Search** | RapidFuzz (String Matching) |
| **Data Pipelines** | OpenFDA ETL scripts, FPDF2 |
| **Storage** | Local JSON Knowledge Bases |

---

## 🤖 Models Used
<!-- 7. Models Used -->
MediScript AI leverages robust, pretrained, foundational checkpoints from the PP-OCR ecosystem, running locally on CPU/GPU.

| Framework | Version | Purpose | Exact Checkpoint |
| :--- | :--- | :--- | :--- |
| PaddleOCR | 2.7.3 | Text Detection | `en_PP-OCRv3_det_infer` (DB Algorithm) |
| PaddleOCR | 2.7.3 | Angle Classification | `ch_ppocr_mobile_v2.0_cls_infer` |
| PaddleOCR | 2.7.3 | Text Recognition | `en_PP-OCRv4_rec_infer` (SVTR_LCNet) |

*Note: The Knowledge Base matching uses deterministic `RapidFuzz` logic rather than neural search to prevent clinical hallucination.*

---

## 📚 Datasets
<!-- 15. Datasets -->
- **OpenFDA Drug Data:** The core matching engine is driven by a localized JSON formulary (`medical_knowledge_base.json`), generated via a custom ETL pipeline pulling directly from the US FDA's open datasets.
- **Synthetic Prescription Dataset:** The core evaluation involved a custom synthetic dataset, consisting of 2,000 challenging cursive prescription images generated for this project.

---

## 🛠️ Installation
<!-- 12. Installation -->

### Quick Start (Windows)
A convenience script is provided to boot both services:
```bash
.\run_mediscript.bat
```

### Manual Setup
```bash
# Clone the repository
git clone https://github.com/SrijaaE/mediscript-.git
cd mediscript-

# Backend Setup
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# Frontend Setup (in a new terminal)
cd ../frontend
npm install
npm run dev
```

---

## 📄 License
<!-- 19. License -->
This project is licensed under the **MIT License**. See the `LICENSE` file for details.

<div align="center">
  <i>Engineered for Clinical Safety.</i>
</div>
