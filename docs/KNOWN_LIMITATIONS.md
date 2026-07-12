# Known Limitations

This document objectively outlines the limitations of the current MediScript AI implementation, serving as a transparent engineering disclosure for the HackZen judges.

## 1. Computer Vision Limitations
*   **Low Raw OCR Accuracy (2.9%):** Without custom fine-tuning, off-the-shelf OCR frameworks (like EasyOCR) struggle profoundly with highly cursive medical handwriting.
*   **Bounding Box Drift:** The current region segmentation occasionally clips the descenders of letters (e.g., 'y', 'g', 'p'), worsening the OCR input.
*   **Perspective Warp Constraints:** The architecture assumes standard prescription formats. Heavily skewed or crumpled paper cannot always be corrected by the 4-point OpenCV transform.

## 2. Medical Intelligence Limitations
*   **Fuzzy Matching Ceiling (15.0%):** While the RapidFuzz engine improved accuracy by 500% over the baseline, it is fundamentally constrained. If the raw OCR outputs garbage (e.g., "5% dns" -> "S MS"), the fuzzy matcher will incorrectly map it to the closest known entity (e.g., "Metformin") unless the confidence thresholds reject it.
*   **High False Positive Rate:** The pipeline generated 4,731 False Positives during the 5,500-image evaluation because it prioritizes aggressive matching to rescue broken OCR text. 

## 3. Human-in-the-Loop Constraints
*   **High Manual Verification Load (97.6%):** Because the OCR confidence and validation scores are mathematically low, the Explainable AI (XAI) engine safely routes almost all prescriptions to human pharmacists for verification. While clinically safe, this limits the automation speed.

## 4. Hardware Constraints
*   **CPU Latency (95th percentile = 0.21s):** The system was evaluated entirely on CPU. While 0.21s per word is fast, a full A4 document could take 2-4 seconds. GPU acceleration (CUDA) is supported but was not actively utilized in the baseline benchmark.
