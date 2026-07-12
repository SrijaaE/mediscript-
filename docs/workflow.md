# Application Workflow

**Product Name:** MediScript AI  
**Document Version:** 1.0  
**Status:** Final  
**Date:** July 2026  

---

## 1. User Interaction Flow

The MediScript AI workflow is designed around the "Human-in-the-loop" paradigm. While the backend completely automates the heavy lifting of extraction and validation, the final authority remains with the clinical user.

1.  **Image Upload:** The user drags and drops a physical prescription image into the React dashboard.
2.  **Automated Processing:** The user clicks "Run Analysis". The dashboard displays a loading state while the FastAPI backend executes the Computer Vision and Medical Intelligence pipelines.
3.  **Explainable Review:** The dashboard presents a dual-pane view:
    *   *Left Pane:* Displays the original cropped prescription.
    *   *Right Pane:* Displays the Explainable AI Dashboard, rendering a structured table of original OCR inputs vs. RapidFuzz validated outputs.
4.  **Verification:** The user reviews any fields flagged with a yellow "Review" badge (Final Confidence < 85%) and notes any missing fields highlighted by the Completeness Checker.
5.  **PDF Export:** Once satisfied, the user clicks "Export Verified PDF", triggering a secondary API call to generate a standardized digital document.

---

## 2. Backend Execution Sequence

The following sequence diagram details the synchronous execution path of the `/api/process-prescription` endpoint.

```mermaid
sequenceDiagram
    participant Client as React Dashboard
    participant API as FastAPI Router
    participant CV as Computer Vision Pipeline
    participant OCR as PaddleOCR Engine
    participant MedEngine as Medical Intelligence Engine

    Client->>API: POST /process-prescription (Image Bytes)
    
    %% Computer Vision Phase
    API->>CV: detect_document(image)
    CV-->>API: cropped_image
    API->>CV: assess_quality(cropped_image)
    CV-->>API: quality_report
    API->>CV: enhance_image(cropped_image)
    CV-->>API: enhanced_image
    API->>CV: segment_regions(enhanced_image)
    CV-->>API: regions_dict (Header, Body, Footer)
    
    %% OCR Phase
    API->>OCR: extract_text_from_regions(regions_dict)
    Note over OCR: 1. PP-OCRv3 Det<br/>2. Angle Cls<br/>3. PP-OCRv4 Rec
    OCR-->>API: List[Dict] (Bounding Boxes, Raw Text)
    
    %% Intelligence Phase
    API->>MedEngine: process_medical_entities(ocr_results)
    Note over MedEngine: 1. Tokenizer & Prefix Stripping<br/>2. Entity Classifier (Noise Drop)<br/>3. RapidFuzz Validation<br/>4. Confidence Scoring
    MedEngine-->>API: Structured Validation JSON
    
    API-->>Client: 200 OK (Quality Report + Validation JSON)
```

---

## 3. Explainable AI Review Process

When the Medical Intelligence Engine processes an OCR string, it formats the result specifically to build trust with the clinical user. The workflow dictates that the user is never presented with an altered string without an explicit explanation.

**Workflow Example:**
1.  **Raw Input:** OCR extracts the fused string `"TabAmoxciln 500Qmg BD"`.
2.  **Lookahead Stripping:** The `MedicineParser` uses regex lookaheads to safely strip the prefix, yielding `"Amoxciln"`.
3.  **Digit Auto-Correction:** The `StrengthParser` identifies the hallucinated "Q" and corrects `"500Qmg"` to `"500mg"`.
4.  **Validation:** RapidFuzz matches `"Amoxciln"` to `"Amoxicillin"` with a 0.92 similarity score from the Dual Database.
5.  **Scoring:** The Confidence module calculates a blended score defined in `config.py`.
6.  **Flagging:** If the blended score falls below `CONFIDENCE_REVIEW_THRESHOLD`, the system sets `verification_required: true`.
7.  **Display:** The UI renders the parsed string, presents the expanded data, and explicitly states: *"RapidFuzz matched 'Amoxicillin' with 92% similarity."*

---

## 4. PDF Generation Workflow

The PDF export is decoupled from the main extraction pipeline to ensure that unverified data is never written to a permanent document.

1.  **Payload Construction:** The React client extracts the `validated_medicine` and `expanded_text` fields from the verified JSON object.
2.  **API Request:** A `POST` request is sent to `/api/export-pdf` containing the structured JSON.
3.  **PDF Generation (`export/pdf_generator.py`):** The `fpdf2` library dynamically draws the verified data into a standardized hospital format.
4.  **Stream Return:** The API returns the raw binary bytes of the PDF with a `Content-Disposition: attachment` header, forcing the user's browser to download the file directly.
