# Documentation Audit

## ❌ To Be Removed
- **Informal Hackathon Language:** Remove sections like "Hackathon Quick Metrics", "The Easy Way (Windows)", and overly conversational tones.
- **Scattered Technical Claims:** Remove fragmented explanations of OCR hallucination normalization that are mixed with architectural reasoning.
- **Unstructured Feature Lists:** Remove the current bullet-point feature list in favor of categorized, structured matrices.

## 🔄 To Be Rewritten
- **Introduction:** Needs to be elevated from a simple description to a compelling problem-solution narrative focusing on clinical safety and Explainable AI.
- **Architecture:** The current text-based description ("Why This OCR Configuration") must be rewritten into a formal pipeline section with distinct stages.
- **Explainable AI (XAI):** Needs deeper elaboration on the exact mechanisms (Reasoning Chain, Confidence Fusion) rather than surface-level bullet points.

## ➕ To Be Added
- **Hero Section:** Proper badging (React, FastAPI, License, etc.), logo placement, and professional tagging.
- **Visuals & Diagrams:** Mermaid diagrams for System Architecture, Data Flow, and Validation Pipelines. Placeholder slots for UI screenshots.
- **Models Matrix:** A formal table detailing exact model checkpoints, versions, and purposes (e.g., PP-OCRv4 Rec, PP-OCRv3 Det).
- **Clinical Safety Layer:** Dedicated section on human-in-the-loop workflows, risk classification, and dose validation.
- **Benchmarks & Datasets:** Formal tables for accuracy metrics and dataset information (RxHand).
- **Limitations & Future Roadmap:** Transparent discussion of current parser limitations and future architecture goals (e.g., Donut, LayoutLM).
- **Developer Guide:** Comprehensive Installation (env vars), Usage, and Contributing guidelines.

## 🔎 To Be Verified
- **Model Checkpoints:** Verified PaddleOCR models in use: `en_PP-OCRv3_det_infer`, `ch_ppocr_mobile_v2.0_cls_infer`, `en_PP-OCRv4_rec_infer`.
- **Metrics:** Verified existing metrics: 23.6% raw accuracy, 50.9% validated accuracy, ~90ms inference on CPU.
- **Dependencies:** Verified versions from `requirements.txt` (PaddleOCR 2.7.3, OpenCV 4.6.0).
