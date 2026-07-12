import numpy as np
import os
from typing import List, Dict, Any

# Disable oneDNN and PIR to bypass Paddle v3 CPU bug on Windows
os.environ["FLAGS_use_mkldnn"] = "0"
os.environ["FLAGS_enable_pir_api"] = "0"

from paddleocr import PaddleOCR
import logging

# Initialize the PaddleOCR model globally so it loads only once at startup.
# PP-OCRv6 is used under the hood by the latest PaddleOCR package.
# use_angle_cls=True helps with rotated text.
logging.getLogger("ppocr").setLevel(logging.WARNING) # Suppress noisy paddle logs
paddle_reader = PaddleOCR(use_angle_cls=True, lang='en')

def extract_text_from_regions_paddle(regions: Dict[str, np.ndarray]) -> List[Dict[str, Any]]:
    """
    Processes segmented regions using PaddleOCR and adapts the output to the standard schema.
    """
    results = []
    
    for region_name, region_img in regions.items():
        if region_img is None or region_img.size == 0:
            continue
            
        ocr_output = paddle_reader.ocr(region_img)
        
        if not ocr_output or not ocr_output[0]:
            continue
            
        # PaddleOCR returns a nested list: [[[[x,y],[x,y],[x,y],[x,y]], ('text', confidence)], ...]
        for line in ocr_output[0]:
            bbox, (text, confidence) = line
            clean_bbox = [[int(pt[0]), int(pt[1])] for pt in bbox]
            
            results.append({
                "region": region_name,
                "text": text,
                "ocr_confidence": float(confidence),
                "bounding_box": clean_bbox
            })
            
    return results

def process_full_image_ocr_paddle(image: np.ndarray) -> List[Dict[str, Any]]:
    """
    Fallback method to process the entire image using PaddleOCR.
    """
    results = []
    ocr_output = paddle_reader.ocr(image)
    
    if not ocr_output or not ocr_output[0]:
        return results
        
    for line in ocr_output[0]:
        bbox, (text, confidence) = line
        clean_bbox = [[int(pt[0]), int(pt[1])] for pt in bbox]
        
        results.append({
            "region": "full_page",
            "text": text,
            "ocr_confidence": float(confidence),
            "bounding_box": clean_bbox
        })
        
    return results
