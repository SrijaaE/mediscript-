"""
MediScript AI - Model Adapters Package
Export symbols for base interface and concrete model adapters.
"""

from .base_adapter import BaseOCRAdapter
from .paddle_adapter import PaddleOCRAdapter
from .trocr_adapter import TrOCRAdapter
from .svtr_adapter import SVTRAdapter
from .doctr_adapter import DocTRAdapter
from .easyocr_adapter import EasyOCRAdapter
from .tesseract_adapter import TesseractAdapter
from .adapter_registry import AdapterRegistry

__all__ = [
    "BaseOCRAdapter",
    "PaddleOCRAdapter",
    "TrOCRAdapter",
    "SVTRAdapter",
    "DocTRAdapter",
    "EasyOCRAdapter",
    "TesseractAdapter",
    "AdapterRegistry"
]
