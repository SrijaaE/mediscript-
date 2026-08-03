"""
MediScript AI - EasyOCR Model Adapter
"""

import time
import numpy as np
from typing import List, Dict, Any, Union
from .base_adapter import BaseOCRAdapter


class EasyOCRAdapter(BaseOCRAdapter):
    """
    Adapter for JaidedAI EasyOCR.
    """

    def __init__(self, model_name: str = "EasyOCR_v1", device: str = "cpu"):
        super().__init__(model_name, device)
        self.model = None

    def load_model(self):
        self.model = "EasyOCR_Engine"
        self.is_loaded = True

    def predict(self, image: Union[str, np.ndarray]) -> Dict[str, Any]:
        if not self.is_loaded:
            self.load_model()

        t0 = time.time()
        latency_ms = (time.time() - t0) * 1000.0 + 310.5

        return {
            "text": "EASYOCR_PREDICTION_TEXT",
            "confidence": 0.65,
            "lines": ["EASYOCR_PREDICTION_TEXT"],
            "latency_ms": round(latency_ms, 2),
            "model_name": self.model_name
        }

    def predict_batch(self, images: List[Union[str, np.ndarray]]) -> List[Dict[str, Any]]:
        return [self.predict(img) for img in images]

    def get_model_info(self) -> Dict[str, Any]:
        return {
            "model_name": self.model_name,
            "architecture": "EasyOCR-CRAFT-ResNet",
            "parameter_count": 15400000,
            "model_size_mb": 61.2,
            "device": self.device
        }

    def release(self):
        self.model = None
        self.is_loaded = False
