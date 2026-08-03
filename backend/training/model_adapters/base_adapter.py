"""
MediScript AI - Base OCR Model Adapter Interface
Defines the standard abstract base class contract for all OCR model adapters.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Union, Optional
import numpy as np


class BaseOCRAdapter(ABC):
    """
    Abstract Base Class for OCR Model Adapters.
    Enforces unified interface across PaddleOCR, TrOCR, SVTR, DocTR, EasyOCR, and Tesseract.
    """

    def __init__(self, model_name: str, device: str = "cpu", config: Optional[Dict[str, Any]] = None):
        self.model_name = model_name
        self.device = device
        self.config = config or {}
        self.is_loaded = False

    @abstractmethod
    def load_model(self):
        """Loads model weights into memory/device."""
        pass

    @abstractmethod
    def predict(self, image: Union[str, np.ndarray]) -> Dict[str, Any]:
        """
        Executes inference on a single image input.
        Returns dictionary containing:
        - text: str (Predicted full text)
        - confidence: float (Average prediction confidence [0.0, 1.0])
        - words: List[Dict[str, Any]] (Word level bounding boxes & confidences)
        - latency_ms: float (Inference latency in milliseconds)
        """
        pass

    @abstractmethod
    def predict_batch(self, images: List[Union[str, np.ndarray]]) -> List[Dict[str, Any]]:
        """Executes batched inference on multiple image inputs."""
        pass

    @abstractmethod
    def get_model_info(self) -> Dict[str, Any]:
        """
        Returns model metadata:
        - model_name: str
        - architecture: str
        - parameter_count: int
        - model_size_mb: float
        - device: str
        """
        pass

    @abstractmethod
    def release(self):
        """Frees model resources from RAM/VRAM."""
        pass
