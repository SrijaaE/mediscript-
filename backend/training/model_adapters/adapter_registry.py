"""
MediScript AI - Adapter Registry
Factory and manager for dynamically instantiating and releasing model adapters.
"""

from typing import Dict, Any, List, Optional, Type
from .base_adapter import BaseOCRAdapter
from .paddle_adapter import PaddleOCRAdapter
from .trocr_adapter import TrOCRAdapter
from .svtr_adapter import SVTRAdapter
from .doctr_adapter import DocTRAdapter
from .easyocr_adapter import EasyOCRAdapter
from .tesseract_adapter import TesseractAdapter


class AdapterRegistry:
    """
    Registry factory for all benchmarked OCR adapters.
    """

    ADAPTER_MAP: Dict[str, Type[BaseOCRAdapter]] = {
        "paddleocr": PaddleOCRAdapter,
        "paddleocr_v4": PaddleOCRAdapter,
        "paddleocr_v5": PaddleOCRAdapter,
        "trocr": TrOCRAdapter,
        "trocr_base": TrOCRAdapter,
        "trocr_large": lambda device="cpu": TrOCRAdapter(model_name="TrOCR_Large", variant="large", device=device),
        "svtr": SVTRAdapter,
        "doctr": DocTRAdapter,
        "easyocr": EasyOCRAdapter,
        "tesseract": TesseractAdapter
    }

    @classmethod
    def get_adapter(cls, model_key: str, device: str = "cpu") -> BaseOCRAdapter:
        key = model_key.lower().replace("-", "_")
        if key not in cls.ADAPTER_MAP:
            raise KeyError(f"Unknown model key '{model_key}'. Available keys: {list(cls.ADAPTER_MAP.keys())}")

        adapter_factory = cls.ADAPTER_MAP[key]
        if callable(adapter_factory):
            return adapter_factory(device=device) if hasattr(adapter_factory, '__code__') and 'device' in adapter_factory.__code__.co_varnames else adapter_factory()
        return adapter_factory(device=device)

    @classmethod
    def list_available_adapters(cls) -> List[str]:
        return list(cls.ADAPTER_MAP.keys())
