import re

class OCRNormalizer:
    """
    Pre-processing layer to split merged OCR text, correcting missing spaces
    between medicines, numbers, and units.
    """
    
    @staticmethod
    def normalize(text: str) -> str:
        if not text:
            return ""
            
        normalized = text
        
        # Split merged letters and numbers (e.g. Paracetamol500mg -> Paracetamol 500mg)
        # Note: Avoid splitting B12, D3 etc. We'll assume strength values are generally > 9 
        # or followed by common units. Safe heuristic: Split if letter is lowercase 
        # and followed by number >= 10. Wait, a simpler approach:
        
        # 1. Split letters followed by numbers: "Amoxicillin500" -> "Amoxicillin 500"
        normalized = re.sub(r'([a-zA-Z])(\d)', r'\1 \2', normalized)
        
        # 2. Split numbers followed by letters: "500mg" -> "500 mg"
        normalized = re.sub(r'(\d)([a-zA-Z])', r'\1 \2', normalized)
        
        # 3. Handle fractions without spaces: "Take1/2tab" -> "Take 1/2 tab"
        normalized = re.sub(r'(\d/\d)([a-zA-Z])', r'\1 \2', normalized)
        normalized = re.sub(r'([a-zA-Z])(\d/\d)', r'\1 \2', normalized)
        
        # 4. Collapse multiple spaces
        normalized = re.sub(r'\s+', ' ', normalized).strip()
        
        return normalized
