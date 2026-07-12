# Product Requirements Document (PRD)

**Product Name:** MediScript AI  
**Document Version:** 1.0  
**Status:** Final  
**Date:** July 2026  

---

## 1. Executive Summary

MediScript AI is an AI-assisted Computer Vision and Explainable AI (XAI) platform designed to digitize, validate, and structure handwritten medical prescriptions. By coupling optical character recognition (OCR) with a deterministic Medical Intelligence Engine, the system mitigates the risk of clinical transcription errors, prevents AI hallucinations, and provides a clear, human-in-the-loop verification dashboard for healthcare professionals. 

## 2. Problem Statement

Handwritten prescriptions remain a pervasive issue in global healthcare. The illegibility of doctors' handwriting frequently leads to:
*   **Medication Errors:** Pharmacists misinterpreting dosages or drug names, resulting in adverse patient events.
*   **Operational Inefficiency:** Hospital staff spending thousands of hours manually digitizing prescriptions into Electronic Health Records (EHR).
*   **Lack of Standardization:** Wide variations in medical abbreviations (e.g., OD, BD, SOS) leading to inconsistent dosing instructions.
*   **Blind Trust in AI:** Existing OCR-based solutions are treated as "black boxes" which frequently hallucinate on cursive handwriting, introducing unacceptable clinical risk.

## 3. Product Vision & Goals

**Vision:** To eradicate medication errors caused by illegible handwriting through the use of deterministic, explainable, and verifiable Computer Vision systems.

**Primary Goals:**
1.  Automatically detect, preprocess, and extract text from unstructured prescription images.
2.  Validate extracted text against standardized drug databases to eliminate OCR hallucinations.
3.  Calculate and present a transparent confidence score to facilitate human-in-the-loop verification.
4.  Generate structured, exportable digital prescriptions.

## 4. Target Audience

*   **Pharmacists:** Require a fast, reliable tool to verify ambiguous handwriting against standard databases before dispensing.
*   **Clinical Staff / Nurses:** Need an automated way to structure unstructured physical documents for EHR entry.
*   **Hospital Administrators:** Focused on compliance, reducing medication error liability, and improving operational throughput.
*   **Patients:** Benefit indirectly from reduced errors and receive cleanly formatted digital PDFs of their prescriptions.

## 5. Key Features & Capabilities

1.  **Computer Vision Document Pipeline:** Automatic prescription edge detection, perspective correction (flattening), and image quality assessment (blur/brightness).
2.  **Adaptive Image Enhancement:** Application of CLAHE (Contrast Limited Adaptive Histogram Equalization) to normalize shadows and lighting artifacts.
3.  **Region Segmentation:** Logical splitting of the document into Header (Patient Info), Body (Medicines), and Footer (Signatures).
4.  **Medical Intelligence Engine:**
    *   Fuzzy string matching against a localized drug database using RapidFuzz.
    *   Rule-based medical abbreviation expansion.
5.  **Explainable AI (XAI) Dashboard:**
    *   A hybrid confidence scorer weighting both raw OCR probability and deterministic database similarity.
    *   A mandatory "Review / Verification" flag for low-confidence outputs.
6.  **Completeness Checker:** Automated scanning for missing mandatory fields (e.g., Date, Dosage, Frequency).
7.  **Digital PDF Export:** Generation of professional, digitally verified prescription documents.

## 6. User Journey

1.  **Upload:** User uploads a photo of a handwritten prescription via the web dashboard.
2.  **Processing (Invisible):** The CV pipeline detects the document, deskews it, and enhances the contrast. The OCR extracts text, and the Medical Engine validates it against the drug database.
3.  **Review:** The user is presented with a dual-pane dashboard. The left pane shows the original image. The right pane shows the "Explainable AI" table (Original OCR vs. Validated Result).
4.  **Verification:** The user reviews any items flagged in yellow (Requires Verification) by the Confidence Engine.
5.  **Export:** The user approves the structured data and clicks "Export PDF" to download the finalized digital prescription.

## 7. Functional Requirements (FRs)

*   **FR1 (Image Ingestion):** The system MUST accept standard image formats (JPEG, PNG).
*   **FR2 (Document Detection):** The system MUST identify a 4-point contour of the paper and apply a perspective warp.
*   **FR3 (Quality Check):** The system MUST assess Laplacian variance and alert the user if the image is too blurry for OCR.
*   **FR4 (OCR Extraction):** The system MUST extract bounding boxes, text, and raw confidence scores using EasyOCR.
*   **FR5 (Drug Validation):** The system MUST fuzzy-match extracted text against the provided drug database and return a similarity score.
*   **FR6 (Abbreviation Expansion):** The system MUST expand predefined abbreviations (e.g., "BD" to "Twice a day").
*   **FR7 (Confidence Scoring):** The system MUST calculate a composite score and flag any entity scoring below 85% for human review.
*   **FR8 (Completeness):** The system MUST verify the existence of standard fields and report a completeness percentage.
*   **FR9 (Export):** The system MUST generate a formatted PDF containing the validated entities.

## 8. Non-Functional Requirements (NFRs)

*   **Performance:** Image processing, OCR, and DB matching SHOULD complete in under 5 seconds to maintain workflow efficiency.
*   **Safety / Reliability:** The system MUST prioritize false negatives (flagging a correct medicine for review) over false positives (silently accepting an incorrect medicine).
*   **Explainability:** The system MUST expose the reasoning behind corrections (e.g., "RapidFuzz matched with 92% similarity") to the end-user.
*   **Modularity:** The CV pipeline, OCR, and Medical Engine MUST remain decoupled to allow swapping of individual components (e.g., upgrading EasyOCR to TrOCR in the future).

## 9. Future Scope

*   **EHR Integration:** Direct HL7 / FHIR compliance for pushing structured data directly into hospital systems like OpenEMR or Epic.
*   **Dosage Sanity Checking:** Implementing hard constraints (e.g., flagging if extracted Paracetamol dosage exceeds 4000mg/day).
*   **Vision-Language Model (VLM) Integration:** Replacing EasyOCR with an on-premise, fine-tuned medical VLM for higher baseline cursive recognition.
*   **Multi-page Support:** Handling complex prescriptions spanning multiple pages.
