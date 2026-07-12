# Database & Knowledge Graph Specification

**Product Name:** MediScript AI  
**Document Version:** 1.0  
**Status:** Final  
**Date:** July 2026  

---

## 1. Overview

MediScript AI operates on a **Localized In-Memory Database Architecture**. To ensure the prototype meets the strict latency requirements of the Computer Vision pipeline (< 5 seconds per request), the system bypasses external relational databases (like PostgreSQL or MySQL) in favor of localized, flat-file dictionaries loaded directly into RAM upon application startup. This guarantees deterministic, zero-latency grounding for the Medical Intelligence Engine.

## 2. Dual-Database Knowledge Graph Architecture

The core Intelligence Engine relies on a dual-database design managed by the `KnowledgeBaseService`. This explicitly separates raw, noisy extraction aliases from canonical, verified medical nomenclature.

### 2.1 Canonical Formulary (`medical_knowledge_base.json`)
This file acts as the absolute source of truth for the final digital prescription, ensuring zero-hallucination outputs.
*   **Format:** JSON Array
*   **Location:** `backend/database/medical_knowledge_base.json`
*   **Current Schema:** Flat array of standardized generic and brand-name medications.

*Example:*
```json
[
  "Paracetamol",
  "Amoxicillin",
  "Ibuprofen",
  "Omeprazole"
]
```

### 2.2 Alias & Extraction Dictionary (`medical_entities.json`)
This file contains the raw, noisy OCR targets (synonyms, brands, abbreviations) extracted from the Synthetic Prescription Dataset. The `KnowledgeBaseService` uses this array to match raw OCR strings, which are then normalized back to the Canonical Formulary if safe.
*   **Format:** JSON Array
*   **Location:** `backend/database/medical_entities.json`

### 2.3 Integration Strategy
*   **Loading:** The `KnowledgeBaseService` (`backend/medical_engine/knowledge_base_service.py`) caches both JSON files into memory as Python lists on startup.
*   **Memory Footprint:** The combined lists consume negligible RAM (< 2MB), ensuring deterministic < 5ms lookups for RapidFuzz.
*   **Safety Fallback:** If `medical_knowledge_base.json` is missing or corrupted, the system implements a `try-except` block to load a minimal hardcoded array to ensure the API never fails during a live demonstration.

## 3. Medical Abbreviations Dictionary (`abbreviations.json`)

Doctors frequently utilize Latin-based shorthand in handwritten prescriptions. The Abbreviations Dictionary serves as a localized mapping tool to translate these acronyms into human-readable instructions for patients and pharmacists.

### 3.1 Schema & Structure
*   **Format:** JSON Key-Value Pairs (`.json`)
*   **Location:** `backend/database/abbreviations.json`
*   **Mapping:** Strict uppercase acronym keys mapped to expanded string values.

*Example:*
```json
{
  "OD": "Once a day",
  "BD": "Twice a day",
  "TDS": "Three times a day",
  "SOS": "If needed (Emergency)"
}
```

### 3.2 Integration Strategy
*   **Expansion Logic:** `backend/medical_engine/abbreviation.py` tokenizes the extracted OCR string. Each token is converted to uppercase and checked against the JSON keys. If a match is found, it is replaced; otherwise, the original token is retained. This preserves punctuation and numbers (e.g., dosages).

## 4. Scaling & Future Scope

While the flat-file, in-memory approach is optimal for a rapid prototype, an enterprise deployment must scale to handle tens of thousands of pharmacological entities.

### 4.1 Enterprise Database Migration
*   **Relational Mapping:** Transitioning the CSV to a PostgreSQL instance utilizing `pg_trgm` (trigram matching) to offload the fuzzy matching logic directly to the database layer.
*   **RxNorm & OpenFDA Integration:** Replacing the localized drug list with the standardized RxNorm nomenclature API provided by the National Library of Medicine (NLM). This allows the system to map extracted drugs directly to universal `RxCUI` identifiers, enabling automated allergy and contraindication checking.
*   **FHIR Compliance:** Structuring the final validated output to comply with the HL7 FHIR (Fast Healthcare Interoperability Resources) `MedicationRequest` resource schema.
