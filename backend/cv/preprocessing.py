import cv2
import numpy as np

def enhance_image(image: np.ndarray) -> np.ndarray:
    """
    Applies Contrast Limited Adaptive Histogram Equalization (CLAHE) 
    and adaptive thresholding to enhance handwritten text against the background.
    """
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image.copy()
        
    # Apply CLAHE to equalize lighting/shadows
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    clahe_img = clahe.apply(gray)
    
    # Denoising
    denoised = cv2.fastNlMeansDenoising(clahe_img, None, 10, 7, 21)
    
    # Adaptive Thresholding to binarize the image (good for OCR)
    # Using Gaussian C thresholding
    binary = cv2.adaptiveThreshold(
        denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
        cv2.THRESH_BINARY, 11, 2
    )
    
    # Sometimes it's better to pass the denoised grayscale to OCR rather than binary,
    # depending on the OCR engine. We'll return the denoised grayscale as it preserves
    # more features for deep learning-based OCR like TrOCR or EasyOCR.
    return denoised

def segment_regions(image: np.ndarray) -> dict:
    """
    Lightweight document layout analysis.
    Assumes standard prescription format:
    Top 20%: Header/Patient Info
    Middle 60%: Medicine List
    Bottom 20%: Doctor Signature
    """
    height = image.shape[0]
    
    header_end = int(height * 0.2)
    body_end = int(height * 0.8)
    
    header = image[0:header_end, :]
    body = image[header_end:body_end, :]
    footer = image[body_end:height, :]
    
    return {
        "header": header,
        "body": body,
        "footer": footer
    }
