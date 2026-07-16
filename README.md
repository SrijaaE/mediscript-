<div align="center">
  <!-- 1. Hero Section -->
  <img src="docs/assets/logo.png" alt="MediScript AI Logo" width="120" height="120" />
  <h1>MediScript AI</h1>
  <p><strong>A Clinical Decision Intelligence Platform for Handwritten Prescriptions</strong></p>

  <p>
    <img src="https://img.shields.io/badge/Python-3.11+-blue.svg" alt="Python" />
    <img src="https://img.shields.io/badge/FastAPI-0.100+-teal.svg" alt="FastAPI" />
    <img src="https://img.shields.io/badge/React-18+-blue.svg" alt="React" />
    <img src="https://img.shields.io/badge/Vite-5.0+-purple.svg" alt="Vite" />
    <img src="https://img.shields.io/badge/PaddleOCR-2.7.3-orange.svg" alt="PaddleOCR" />
    <img src="https://img.shields.io/badge/OpenCV-4.6.0-green.svg" alt="OpenCV" />
    <img src="https://img.shields.io/badge/RapidFuzz-3.0+-yellow.svg" alt="RapidFuzz" />
    <img src="https://img.shields.io/badge/License-MIT-lightgrey.svg" alt="License" />
    <img src="https://img.shields.io/github/stars/username/MediScript-AI?style=social" alt="GitHub Stars" />
    <img src="https://img.shields.io/badge/HackZen-Grand_Finale-gold.svg" alt="HackZen" />
    <img src="https://img.shields.io/badge/Healthcare-AI-red.svg" alt="Healthcare AI" />
    <img src="https://img.shields.io/badge/Version-1.0.0--beta-blue.svg" alt="Version" />
  </p>
</div>

---

## 📸 Platform Overview
<!-- 2. Hero Screenshot -->
<details open>
<summary><strong>View Application Screenshots</strong></summary>

| Platform Dashboard | Pipeline Execution | PDF Export |
|:---:|:---:|:---:|
| ![Landing Page](docs/assets/screenshots/landing_page.png)<br>*Clinical Decision Dashboard* | ![Pipeline](docs/assets/screenshots/pipeline.png)<br>*Execution Pipeline & Safety Audit* | ![PDF Export](docs/assets/screenshots/pdf_export.png)<br>*Generated Clinical PDF* |

</details>

---

## 📖 Introduction
<!-- 3. Introduction -->
Handwritten medical prescriptions represent a critical vulnerability in global healthcare systems. Illegible handwriting frequently leads to transcription errors, incorrect dosing, and adverse drug events. While general-purpose OCR models exist, they often fail catastrophically on dense, cursive medical terminology, hallucinating entirely incorrect drug names.

**MediScript AI** is a production-grade research prototype that bridges the gap between chaotic handwritten prescriptions and safe digital health records. It goes beyond simple OCR by utilizing a deterministic Medical Intelligence Engine. By treating OCR predictions not as absolute truth, but as mathematical probabilities that must be strictly validated against an established clinical Knowledge Base, MediScript AI ensures clinical safety through Explainable AI (XAI) and deterministic reasoning without relying on unpredictable LLM hallucinations.

---

## ✨ Features
<!-- 4. Features -->
MediScript AI separates feature components to ensure strict boundaries between raw extraction and clinical validation.

### 🧠 Artificial Intelligence & Computer Vision
- **Advanced Document Understanding:** Automatic edge detection, perspective transformation, and CLAHE illumination correction.
- **Dense Text Extraction:** Utilizes PaddleOCR PP-OCRv4 architecture fine-tuned for dense multilingual contexts.
- **Auto-Rotation & Skew Correction:** Deterministic angle classification to normalize orientation.

### ⚕️ Medical Intelligence
- **Prescription Block Builder (PBB):** Spatially aware recursive algorithm to reconstruct disconnected OCR bounding boxes into cohesive clinical blocks (Drug, Dose, Route, Frequency).
- **Fuzzy Lexical Normalization:** Utilizes Levenshtein distance (`RapidFuzz`) to map noisy OCR output to standard clinical terminology.
- **Zero-Hallucination Parsing:** Capitalization lookahead and suffix stripping explicitly designed to protect valid medical vocabulary while removing OCR artifacts.

### 🛡️ Clinical Safety & Explainability
- **Human-in-the-Loop Workflow:** Hardcoded confidence thresholds that immediately flag uncertain predictions with `REVIEW_REQUIRED`.
- **Explainable Reasoning Chains:** Interactive UI that visually maps the exact token stripping, spelling correction, and fuzzy matching path taken by the AI.
- **Plausibility Hardening:** Entity Classifiers that filter out non-medical noise (e.g., Dates, Physician Names) from the drug array.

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
    A[Prescription Image] -->|Upload| B(OpenCV Preprocessing)
    B --> C(PaddleOCR Inference)
    C -->|Bounding Boxes + Text| D(Prescription Block Builder)
    D --> E(Medical Tokenizer & Parser)
    E --> F{Medical Engine}
    F <-->|Levenshtein Distance| G[(Knowledge Base)]
    F --> H(Confidence Engine)
    H --> I[Clinical Safety Layer]
    I -->|Verified/Review Needed| J[Digital Prescription Array]
    J --> K[PDF Export]
```

### Validation Pipeline
```mermaid
graph LR
    A[Raw OCR String: 'TabOmeprazole'] --> B[Prefix Stripper]
    B -->|'Omeprazole'| C[RapidFuzz Matcher]
    C -->|98% Match| D[Knowledge Base: 'Omeprazole 20mg']
    D --> E[Confidence Scoring]
```

---

## ⚙️ Technology Stack
<!-- 6. Technology Stack -->

| Category | Technologies |
| :--- | :--- |
| **Frontend** | React 18, Vite, Vanilla CSS |
| **Backend** | Python 3.11, FastAPI, Uvicorn, Pydantic |
| **Computer Vision** | OpenCV (`opencv-python 4.6.0.66`), Numpy |
| **AI / OCR** | PaddleOCR 2.7.3, PaddlePaddle 2.6.2 |
| **NLP & Search** | RapidFuzz (String Matching) |
| **Export Utilities** | FPDF2 |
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

## 🔄 Execution Pipeline
<!-- 8. Pipeline -->
The end-to-step transformation of a handwritten document into a safe digital asset:

1. **Input:** User uploads a raw medical image.
2. **Image Quality Assessment:** Fast CV checks drop hopelessly blurred or dark images before expensive processing (Module 1).
3. **Adaptive Image Enhancement:** The image undergoes 3 parallel CV pipelines (CLAHE, Adaptive Threshold, Morphological Closing) to handle diverse lighting and noise (Module 2).
4. **Parallel OCR Inference:** PaddleOCR extracts text from all 3 pipelines simultaneously. The result with the highest structural confidence wins.
5. **Advanced Prescription Block Builder:** A spatial engine groups lines using dynamic median height, bounding-box overlap, and indentation logic to handle multi-column formats (Module 3).
6. **Advanced Normalization:** Regex heuristics untangle merged strings (e.g., `TabParacetmol500mg`) and fix OCR digit confusion (`5OOmg` -> `500 mg`) (Module 4).
7. **Recoverability Engine:** A deterministic safety layer flags catastrophic OCR failures (like `W_`) immediately, bypassing the Knowledge Base to prevent hallucinations (Module 5).
8. **Knowledge Base Lookup & RapidFuzz:** Validates the cleaned string against the clinical database.
9. **Clinical Safety Layer:** Applies safety thresholds to trigger `REVIEW_REQUIRED`.
10. **Digital Prescription:** The final structured JSON object is generated.

---

## 🔍 Explainable AI (XAI)
<!-- 9. Explainable AI -->
To ensure pharmacist trust, MediScript AI provides an **Inspect Mode** for every parsed clinical entity. 
Instead of a black box output, the system exposes its entire reasoning chain (XAI v2):
- **Raw OCR Trajectory:** Displays exactly which Adaptive CV Pipeline (e.g. `morphological_closing`) produced the raw OCR output.
- **Normalization Transparency:** Shows exactly how regex heuristics modified the raw text before sending it to the database.
- **Candidate Ranking:** The top 5 closest matches from the Knowledge Base are always returned to the frontend.
- **Confidence Fusion:** The UI breaks down the final confidence score into its constituent parts (Raw OCR Confidence vs. Fuzzy Match Confidence).

---

## 🏥 Clinical Safety
<!-- 10. Clinical Safety -->
MediScript AI is engineered around the principle that automated medical extraction is inherently dangerous without human oversight.
- **Review Required Flags:** Any prescription entity with a confidence score below a defined threshold is locked and visually flagged. It cannot be exported to PDF without explicit manual approval.
- **Risk Classification:** Entity Classifiers strip out false positives (hospital headers, dates) to prevent them from being accidentally classified as obscure medication.
- **Limitations:** The system currently does not perform autonomous dosage contraindication checks; it relies solely on accurately digitizing the physician's literal written intent.

---

## 📁 Project Structure
<!-- 11. Project Structure -->
```text
MediScript-AI/
├── frontend/                     # React 18 Dashboard (Vite)
│   ├── src/
│   │   ├── components/           # UI Components (Clinical, Export, Validation)
│   │   ├── hooks/                # Custom React Hooks
│   │   └── index.css             # Vanilla CSS Design System
├── backend/                      # FastAPI Server
│   ├── cv/                       # OpenCV Preprocessing Pipelines
│   ├── document_understanding/   # PaddleOCR Wrappers & PBB
│   ├── medical_engine/           # Validation, Tokenizers, RapidFuzz
│   ├── database/                 # JSON Knowledge Bases & Aliases
│   ├── export/                   # FPDF2 Generator
│   ├── config.py                 # Centralized Thresholds & Scoring Configs
│   └── main.py                   # FastAPI Application Entrypoint
└── docs/                         # Technical Documentation & Assets
```

---

## 🛠️ Installation
<!-- 12. Installation -->

### Prerequisites
- Python 3.11+
- Node.js 18+
- npm 9+

### Backend Setup
```bash
# Clone the repository
git clone https://github.com/username/MediScript-AI.git
cd MediScript-AI/backend

# Create and activate virtual environment
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start the FastAPI server
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```
*API Docs available at: `http://localhost:8000/docs`*

### Frontend Setup
```bash
cd ../frontend

# Install dependencies
npm install

# Start the Vite development server
npm run dev
```
*Application available at: `http://localhost:5173`*

### Quick Start (Windows)
A convenience script is provided to boot both services:
```bash
.\run_mediscript.bat
```

---

## 🚀 Usage
<!-- 13. Usage -->
1. **Launch the platform** by starting the backend and frontend servers.
2. **Upload a Prescription** using the drag-and-drop interface on the landing page.
3. **Monitor the Pipeline** as the image is preprocessed, inferenced, and validated by the Medical Engine.
4. **Inspect & Validate** results in the Clinical Dashboard. Use the 'Inspect Mode' to review the AI's reasoning for flagged `REVIEW_REQUIRED` entities.
5. **Export PDF** once all entities are validated to generate a clinical-grade digital prescription.

---

## 📊 Benchmarks
<!-- 14. Benchmarks -->
*All benchmarks were executed locally on an Intel/AMD CPU environment.*

| Metric | Result | Description |
| :--- | :--- | :--- |
| **Raw OCR Accuracy** | 23.6% | Direct string matching output from PaddleOCR (PP-OCRv4). |
| **Validated Accuracy** | 50.9% | Accuracy after passing through the Medical Intelligence Engine (RapidFuzz + PBB). |
| **Inference Time** | ~90ms | Average end-to-end processing time per image slice (CPU). |

---

## 📚 Datasets
<!-- 15. Datasets -->
- **Synthetic Prescription Dataset:** The core evaluation involved a custom synthetic dataset, consisting of 2,000 challenging cursive prescription images generated for this project.
- **Clinical Knowledge Base:** The medical matching engine is driven by a localized JSON formulary (`medical_knowledge_base.json`), mapping raw medication aliases to verified generic nomenclature.

---

## ⚠️ Limitations
<!-- 16. Limitations -->
- **Extremely Cursive Handwriting:** PaddleOCR struggles with doctors' handwriting that completely lacks structural definition.
- **Layout Nuances:** The current Prescription Block Builder (PBB) relies on vertical proximity. Highly irregular spatial layouts may cause grouping failures.
- **Knowledge Base Scope:** The deterministic matching is strictly limited by the comprehensiveness of the provided `medical_knowledge_base.json`. Out-of-vocabulary drugs will trigger a low confidence score and require human entry.

---

## 🛣️ Future Roadmap
<!-- 17. Future Roadmap -->
- **Short-Term:** Implement bounding-box overlays directly in the frontend UI to allow users to visually verify which word corresponds to which extraction.
- **Medium-Term:** Shift to a proper Graph Database (Neo4j) for the Clinical Knowledge Base to map complex drug-drug interactions.
- **Research (Next-Gen Architecture):** Evaluate multimodal architectures (e.g., Microsoft **Florence-2**, **TrOCR**, or **Donut**) to eliminate the pipeline dependency on discrete bounding-box detection, moving towards end-to-end semantic extraction while retaining the deterministic safety layer.

---

## 🤝 Contributing
<!-- 18. Contributing -->
We welcome contributions from engineers, researchers, and clinicians.
1. Fork the repository.
2. Create your feature branch (`git checkout -b feature/ClinicalFeature`).
3. Ensure all tests pass and typing is strictly enforced.
4. Commit your changes (`git commit -m 'Add new ClinicalFeature'`).
5. Push to the branch (`git push origin feature/ClinicalFeature`).
6. Open a formal Pull Request outlining the clinical/technical impact.

---

## 📄 License
<!-- 19. License -->
This project is licensed under the **MIT License**. See the `LICENSE` file for details.

---

## 🙏 Acknowledgements
<!-- 20. Acknowledgements -->
- **[PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR):** For the incredible PP-OCRv4 foundations.
- **[OpenCV](https://opencv.org/):** For robust document computer vision utilities.
- **[RapidFuzz](https://github.com/maxbachmann/RapidFuzz):** For hyper-fast Levenshtein distance calculations.
- **[FastAPI](https://fastapi.tiangolo.com/) & [React](https://reactjs.org/):** For enabling the highly responsive architecture.
- **Synthetic Prescription Dataset:** For providing the challenging data necessary to stress-test the system.

<div align="center">
  <i>Engineered for Clinical Safety.</i>
</div>
