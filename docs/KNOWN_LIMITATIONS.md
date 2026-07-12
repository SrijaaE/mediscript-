# Known Limitations & Future Work

This document objectively outlines the limitations of the current MediScript AI implementation and our technical roadmap for the future, serving as a transparent engineering disclosure for the Hackathon judges.

## 1. Computer Vision Limitations
*   **Pretrained Model Constraints (23.6% Raw OCR):** While upgrading to PaddleOCR significantly improved accuracy over EasyOCR, we are currently utilizing the official pretrained checkpoints (`en_PP-OCRv3_det_infer`, `en_PP-OCRv4_rec_infer`). The SVTR_LCNet recognition model fundamentally struggles with severe doctor overwriting and extreme cursive script because it was primarily trained on printed documents.
*   **Perspective Warp Constraints:** The architecture assumes standard prescription formats. Heavily skewed, crumpled, or torn paper cannot always be corrected by the 4-point OpenCV transform.

## 2. Medical Intelligence Limitations
*   **Levenshtein Distance Ceiling (50.9% Validated Accuracy):** Our Medical Intelligence Engine mathematically rescued the accuracy from 23.6% to 50.9%. However, if the raw PaddleOCR output is complete garbage (e.g., severe paper glare causes a medicine to be read as just `"S MS"`), the fuzzy matcher cannot safely resolve it, forcing the system to explicitly flag it for manual review.
*   **Complex Multi-Line Prescriptions:** The current `PrescriptionBlockBuilder` groups text linearly by Y-coordinates. Complex vertical brackets or multi-directional arrows drawn by doctors to group medications can confuse the spatial parsing logic.

## 3. Human-in-the-Loop Constraints
*   **High Manual Verification Load:** Because clinical safety is our absolute priority, the Explainable AI (XAI) engine safely routes any uncertain output (Final Confidence < 85%) to human pharmacists for verification. While clinically safe and eliminating automated hallucinations, this currently limits total automation speed.

---

## 4. Future Work Roadmap

### 4.1 Fine-Tuning PaddleOCR
Instead of relying on the official pretrained checkpoints, the immediate next step is to fine-tune the `en_PP-OCRv4_rec_infer` (SVTR) recognition model directly on our Synthetic Prescription Dataset. By exposing the model specifically to heavily cursive medical handwriting, we project raw extraction accuracy will jump significantly.

### 4.2 Upgrading OCR Frameworks
As new releases become available, we plan to evaluate:
*   **PP-OCRv4 Server Models:** Currently, we use the lightweight mobile inference models for speed. Upgrading to the heavy server-side models will improve accuracy at the cost of higher compute latency.
*   **Future PP-OCR Architectures:** Testing PP-OCRv5/v6 or PaddleOCR-VL if they offer superior dense-text localization.

### 4.3 Multi-Modal Document Understanding
We plan to explore End-to-End Visual Document Understanding (VDU) models such as:
*   **Donut (Document Understanding Transformer):** A completely OCR-free architecture that maps images directly to JSON.
*   **LayoutLMv3:** To better understand complex spatial layouts, tables, and vertical brackets in hospital prescriptions without relying purely on deterministic Python grouping logic.
