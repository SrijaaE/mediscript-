import re
from typing import List, Dict, Any

class PrescriptionCleaner:
    @staticmethod
    def clean_text(text: str) -> str:
        if not text:
            return text
            
        # Remove duplicate spaces
        text = re.sub(r'\s+', ' ', text)
        
        # Normalize punctuation
        text = text.replace(' ,', ',').replace(' .', '.')
        
        # Normalize brackets
        text = text.replace('( ', '(').replace(' )', ')')
        
        # Standardize units spacing
        # e.g. 500 mg -> 500mg, 10 ml -> 10ml, 2 % -> 2%
        text = re.sub(r'\b(\d+(?:\.\d+)?)\s+(mg|ml|mcg|g|l)\b', r'\1\2', text, flags=re.IGNORECASE)
        text = re.sub(r'(\d)\s+%', r'\1%', text)
        
        # Common OCR Artifacts
        text = text.replace('|', 'I').replace('[', '(').replace(']', ')')
        
        return text.strip()


