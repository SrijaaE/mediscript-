import cv2
import numpy as np

def assess_quality(image: np.ndarray) -> dict:
    """
    Evaluates image quality for OCR readiness.
    Checks for blur and brightness.
    """
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image
        
    # Blur detection using variance of the Laplacian
    laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
    contrast = np.std(gray)
    is_blurry = laplacian_var < 2.0 and contrast < 5.0
    
    # Brightness detection
    mean_brightness = np.mean(gray)
    is_too_dark = mean_brightness < 10.0 and contrast < 0.5
    is_too_bright = mean_brightness > 254.8 and contrast < 0.5
    
    status = "Good"
    if is_blurry:
        status = "Blurry"
    elif is_too_dark:
        status = "Too Dark"
    elif is_too_bright:
        status = "Too Bright"
        
    return {
        "laplacian_variance": float(laplacian_var),
        "mean_brightness": float(mean_brightness),
        "is_blurry": bool(is_blurry),
        "is_too_dark": bool(is_too_dark),
        "is_too_bright": bool(is_too_bright),
        "status": status,
        "ocr_ready": not (is_blurry or is_too_dark or is_too_bright)
    }
