import cv2
import numpy as np
from typing import List, Dict, Callable

class AdaptiveEnhancement:
    """
    Module 2: Adaptive Image Enhancement
    Provides multiple distinct preprocessing pipelines to maximize the chance 
    of successful OCR extraction under varying lighting and noise conditions.
    """
    
    @staticmethod
    def pipeline_clahe(image: np.ndarray) -> np.ndarray:
        """Applies CLAHE (Contrast Limited Adaptive Histogram Equalization)."""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        return clahe.apply(gray)
        
    @staticmethod
    def pipeline_adaptive_threshold(image: np.ndarray) -> np.ndarray:
        """Applies Gaussian Adaptive Thresholding for severe shadow cases."""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
        # Mild blur to remove high-frequency noise before thresholding
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        thresh = cv2.adaptiveThreshold(
            blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
            cv2.THRESH_BINARY, 11, 2
        )
        return thresh
        
    @staticmethod
    def pipeline_morphological(image: np.ndarray) -> np.ndarray:
        """Applies Morphological Closing to connect broken text strokes."""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
        # Binarize first
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
        
        # Connect broken strokes
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
        closed = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
        
        # Invert back for OCR (black text on white background)
        return cv2.bitwise_not(closed)
        
    @classmethod
    def get_all_pipelines(cls) -> Dict[str, Callable[[np.ndarray], np.ndarray]]:
        """Returns all available enhancement pipelines."""
        return {
            "clahe": cls.pipeline_clahe,
            "adaptive_thresh": cls.pipeline_adaptive_threshold,
            "morphological": cls.pipeline_morphological
        }
