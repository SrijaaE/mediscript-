# Architecture Document

**Product Name:** MediScript AI  
**Document Version:** 1.0  
**Status:** Final  
**Date:** July 2026  

---

## 1. High-Level Architecture

MediScript AI utilizes a unidirectional pipeline architecture. Data flows linearly from image ingestion, through Computer Vision preprocessing, optical extraction, and finally into a deterministic Medical Intelligence validation engine before being served back to the client.

```mermaid
graph TD
    %% Client Layer
    Client[React Frontend Dashboard] -- "Multipart Form Data (Image)" --> API[FastAPI Backend]

    %% CV Pipeline Layer
    subgraph Computer Vision Pipeline
        API --> DocDetect[Document Edge Detection & Warp]
        DocDetect --> QualCheck[Image Quality Assessment]
        QualCheck --> CLAHE[CLAHE Illumination Correction]
        CLAHE --> Segment[Region Segmentation]
    end

    %% OCR Layer
    subgraph OCR Engine
        Segment --> PPOCR_Det[PP-OCRv3 Detection]
        PPOCR_Det --> Crop[Region Crop]
        Crop --> AngleCls[Angle Classifier]
        AngleCls --> PPOCR_Rec[PP-OCRv4 Recognition]
        PPOCR_Rec --> BlockBuilder[Prescription Block Builder]
    end

    %% Medical Intelligence Layer
    subgraph Medical Intelligence Engine
        BlockBuilder --> TokenEngine[Token Engine & Parsers]
        TokenEngine --> EntityCls[Entity Plausibility Classifier]
        EntityCls --> Fuzzy[RapidFuzz Drug Validation]
        Fuzzy <--> DB[(Dual Local Database)]
        Fuzzy --> Conf[Confidence Scorer]
        Conf --> Complete[Completeness Checker]
    end

    %% Explainable AI / Return
    Medical Intelligence Engine -- "Structured JSON" --> XAI[Explainable AI Formatter]
    XAI --> API
    API -- "Verification Dashboard Payload" --> Client
    
    %% Export
    Client -- "Verified JSON" --> PDFGen[PDF Export Engine]
    PDFGen -- "PDF Blob" --> Client
```

---

## 2. Component Directory Structure

The system is organized into decoupled domain modules:

```text
MediScript-AI/
├── frontend/                     # React UI (Client Layer)
│   ├── src/
│   │   ├── App.jsx               # Dashboard Container & Pipeline Controller
│   │   ├── index.css             # Vanilla CSS Styling
│   └── package.json
│
├── backend/                      # FastAPI (Server Layer)
│   ├── main.py                   # API Router & Pipeline Orchestrator
│   │
│   ├── cv/                       # Computer Vision Domain
│   │   ├── document_detection.py # Contour and warp logic
│   │   ├── preprocessing.py      # CLAHE and Region Segmentation
│   │   └── quality.py            # Laplacian blur detection
│   │
│   ├── document_understanding/   # Document Parsing Domain
│   │   └── prescription_block_builder.py # Recursive spatial block clustering
│   │
│   ├── ocr/                      # Extraction Domain
│   │   └── paddle_extraction.py  # PaddleOCR execution pipeline
│   │
│   ├── medical_engine/           # Intelligence Domain
│   │   ├── engine.py             # Internal logic orchestrator
│   │   ├── tokenizer.py          # TokenEngine for semantic stripping
│   │   ├── medicine_parser.py    # Lookahead capitalization & prefix stripping
│   │   ├── strength_parser.py    # OCR digit auto-correction logic
│   │   ├── entity_classifier.py  # Plausibility filtering (e.g. Header drops)
│   │   ├── validation.py         # RapidFuzz validation logic
│   │   ├── knowledge_base_service.py # Dual-database access layer
│   │   ├── confidence.py         # Dynamic scoring based on config
│   │   ├── completeness.py       # Rule-based mandatory checks
│   │   └── models.py             # Internal data classes (MedicineEntity)
│   │
│   ├── config.py                 # Centralized configuration (Thresholds)
│   ├── database/                 # Structured Data Layer
│   │   ├── medical_knowledge_base.json # Canonical verified formulary
│   │   └── medical_entities.json       # Extracted Synthetic Dataset aliases/synonyms
│   │   └── abbreviations.json    # Standard acronyms
│   │
│   └── export/                   # Output Domain
│       └── pdf_generator.py      # FPDF2 generation logic
```

---

## 3. Pipeline Stages

### Stage 1: Ingestion & Routing
The React client uploads the raw image to the `/api/process-prescription` endpoint. The FastAPI router (`main.py`) acts as the orchestrator, passing the payload sequentially through the domain modules.

### Stage 2: Computer Vision Normalization
Raw smartphone photos contain skew, shadows, and noise. 
1. `document_detection.py` isolates the paper from the background using Canny edge detection.
2. `preprocessing.py` standardizes the lighting and applies layout analysis to logically separate the document into Header, Body, and Footer regions, preventing signature ink from interfering with drug name OCR.

### Stage 3: OCR Extraction
The enhanced, deskewed regions are passed to `EasyOCR`. Bounding boxes and raw text strings are extracted along with an initial confidence probability.

### Stage 4: Deterministic Grounding (Medical Intelligence)
Raw OCR output is fundamentally untrustworthy for medical applications.
1. Extracted strings are passed to `validation.py`, which uses Levenshtein distance (`RapidFuzz`) against a local medical database to identify the true intended drug.
2. The `confidence.py` module calculates an Explainable AI score, weighting the database match higher than the OCR output.
3. The `completeness.py` module audits the parsed entities against a mandatory field schema.

### Stage 5: Client Verification & Export
The backend returns a deeply structured JSON object. The React frontend consumes this object to render an interactive Explainable AI dashboard. Once the user approves the flagged items, the verified data is sent to `/api/export-pdf` to generate the final document.

---

## 4. Key Engineering Decisions & Trade-offs

1.  **Deterministic NLP vs. Vision-Language Models (VLMs):** 
    *   *Decision:* Implemented `RapidFuzz` string matching against a local database instead of using a VLM API (like GPT-4o or Claude).
    *   *Trade-off:* VLMs can interpret cursive better, but they introduce non-deterministic hallucinations and high latency. Our architecture guarantees a 0% hallucination rate because it can only match against predefined, safe medical terms.
2.  **Stateless Processing:**
    *   *Decision:* The API does not write files to a database or disk. It processes images in memory and returns JSON immediately.
    *   *Trade-off:* We lose historical logging in exchange for massive security compliance (no HIPAA data at rest) and high throughput.
3.  **Client-Side PDF Trigger:**
    *   *Decision:* The PDF is generated via a secondary API call *after* human verification, rather than automatically at the end of the CV pipeline.
    *   *Trade-off:* This requires a second network request, but it enforces the "Human-in-the-Loop" safety paradigm crucial for clinical software.
