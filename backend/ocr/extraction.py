import numpy as np
from typing import List, Dict, Any

# Import configurations
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import OCR_ENGINE

# Lazy load OCR engines to prevent loading heavy models if they aren't configured
easy_reader = None

def get_easy_reader():
    global easy_reader
    if easy_reader is None:
        import easyocr
        easy_reader = easyocr.Reader(['en'], gpu=False)
    return easy_reader

def extract_text_from_regions(regions: Dict[str, np.ndarray]) -> List[Dict[str, Any]]:
    """
    Facade routing to the configured OCR engine (EasyOCR vs PaddleOCR).
    """
    if OCR_ENGINE == "paddle":
        from ocr.paddle_extraction import extract_text_from_regions_paddle
        return extract_text_from_regions_paddle(regions)
    else:
        results = []
        reader = get_easy_reader()
        for region_name, region_img in regions.items():
            if region_img is None or region_img.size == 0:
                continue
            ocr_output = reader.readtext(region_img)
            for bbox, text, confidence in ocr_output:
                clean_bbox = [[int(pt[0]), int(pt[1])] for pt in bbox]
                results.append({
                    "region": region_name,
                    "text": text,
                    "ocr_confidence": float(confidence),
                    "bounding_box": clean_bbox
                })
        return results

def process_full_image_ocr(image: np.ndarray) -> Dict[str, Any]:
    """
    Facade fallback routing for full image OCR.
    Now returns a dict containing results, OQI, branch, and reason.
    """
    if OCR_ENGINE == "paddle":
        from ocr.paddle_extraction import process_full_image_ocr_paddle
        return process_full_image_ocr_paddle(image)
    else:
        results = []
        reader = get_easy_reader()
        ocr_output = reader.readtext(image)
        for bbox, text, confidence in ocr_output:
            clean_bbox = [[int(pt[0]), int(pt[1])] for pt in bbox]
            results.append({
                "region": "full_page",
                "text": text,
                "ocr_confidence": float(confidence),
                "bounding_box": clean_bbox,
                "normalized_bounding_box": [[0.0,0.0],[0.0,0.0],[0.0,0.0],[0.0,0.0]], # EasyOCR fallback dummy
                "cv_pipeline": "easyocr_baseline"
            })
        return {
            "results": results,
            "oqi": 0.0,
            "branch": "easyocr",
            "reason": "EasyOCR executed directly."
        }
