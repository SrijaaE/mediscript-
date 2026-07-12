# Database & Knowledge Graph Specification

**Product Name:** MediScript AI  
**Document Version:** 1.0  
**Status:** Final  
**Date:** July 2026  

---

## 1. Overview

MediScript AI operates on a **Localized In-Memory Database Architecture**. To ensure the prototype meets the strict latency requirements of the Computer Vision pipeline (< 5 seconds per request), the system bypasses external relational databases (like PostgreSQL or MySQL) in favor of localized, flat-file dictionaries loaded directly into RAM upon application startup. This guarantees deterministic, zero-latency grounding for the Medical Intelligence Engine.

## 2. Drug Nomenclature Database (`drug_database.csv`)

The Drug Database acts as the absolute source of truth for the RapidFuzz validation engine, eliminating OCR hallucinations by constraining outputs to known, safe medical terminologies.

### 2.1 Schema & Structure
*   **Format:** Comma-Separated Values (`.csv`)
*   **Location:** `backend/database/drug_database.csv`
*   **Current Schema:** Single column (`drug_name`) containing standard generic and brand-name medications.

*Example:*
```csv
drug_name
Paracetamol
Amoxicillin
Ibuprofen
Azithromycin
Metformin
```

### 2.2 Integration Strategy
*   **Loading:** The CSV is parsed via Python's built-in `csv.DictReader` directly into a Python `list` within `backend/medical_engine/validation.py`.
*   **Memory Footprint:** A list of 1,000 strings consumes negligible RAM (< 1MB), making it highly efficient for the hackathon prototype.
*   **Safety Fallback:** If the CSV file is deleted or corrupted, the system implements a `try-except FileNotFoundError` block that loads a hardcoded array of essential medicines to ensure the API never fails during a live demonstration.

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
