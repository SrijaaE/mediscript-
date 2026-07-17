import cv2
import numpy as np

class ImageQualityAssessor:
    """
    Module 1: Image Quality Assessment
    Evaluates basic image parameters to determine if the image is readable
    before passing it to expensive OCR processing.
    """
    
    @staticmethod
    def assess_quality(image: np.ndarray) -> dict:
        """
        Assess blur, brightness, contrast, and noise.
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
        
        # 1. Blur Detection (Laplacian Variance)
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        
        # 2. Brightness (Mean Pixel Intensity)
        brightness = np.mean(gray)
        
        # 3. Contrast (Standard Deviation of Pixel Intensity)
        contrast = np.std(gray)
        
        # Calculate a normalized Quality Score (0 to 100)
        # Higher laplacian variance is better (less blurry).
        # We cap laplacian contribution at a reasonable max (e.g. 1000).
        blur_score = min(laplacian_var / 1000.0, 1.0) * 100
        
        is_too_blurry = laplacian_var < 50.0  # Empirical threshold for extreme blur
        is_too_dark = brightness < 20.0
        # Standard white paper documents have high mean brightness (often > 240).
        # Only reject if it's completely washed out (near 255).
        is_too_bright = brightness > 253.0
        
        is_recoverable = not (is_too_blurry or is_too_dark or is_too_bright)
        
        return {
            "blur_variance": float(laplacian_var),
            "brightness": float(brightness),
            "contrast": float(contrast),
            "quality_score": float(blur_score),
            "is_recoverable": is_recoverable,
            "rejection_reason": "Too Blurry" if is_too_blurry else 
                                "Too Dark" if is_too_dark else 
                                "Too Bright" if is_too_bright else None
        }
