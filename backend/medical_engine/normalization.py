import re

class OCRNormalizer:
    """
    Module 4: Advanced OCR Normalization
    Fixes merged tokens, digit confusion (O vs 0, l vs 1), and recovers spacing and punctuation.
    """
    
    @staticmethod
    def normalize(text: str) -> str:
        if not text:
            return ""
            
        normalized = text
        
        # 1. OCR Digit Confusion Recovery (O -> 0, l -> 1) within numbers
        # e.g., 5OOmg -> 500mg. Only do this if flanked by numbers or units.
        normalized = re.sub(r'(?<=\d)[oO]+(?=mg|mcg|ml|g|\d|$)', '0', normalized, flags=re.IGNORECASE)
        # Handle 'l-0-l' or '1-O-1' frequency patterns
        normalized = re.sub(r'([1lI|]+)[-_\s]*([0oO]+)[-_\s]*([1lI|]+)', '1-0-1', normalized, flags=re.IGNORECASE)
        
        # 2. Split merged letters and numbers
        # "Paracetmol500mg" -> "Paracetmol 500mg"
        # Protect B12, D3 by ensuring the number is larger (at least two digits) OR followed by a unit
        normalized = re.sub(r'([a-zA-Z])(\d{2,})', r'\1 \2', normalized)
        normalized = re.sub(r'([a-zA-Z])(\d+)(mg|ml|mcg|g|iu|/|%|kg)\b', r'\1 \2\3', normalized, flags=re.IGNORECASE)
        
        # 3. Split numbers followed by letters (Units)
        # "500mg" -> "500 mg"
        normalized = re.sub(r'(\d)([a-zA-Z])', r'\1 \2', normalized)
        
        # 4. Handle fractions without spaces: "Take1/2tab" -> "Take 1/2 tab"
        normalized = re.sub(r'(\d/\d)([a-zA-Z])', r'\1 \2', normalized)
        normalized = re.sub(r'([a-zA-Z])(\d/\d)', r'\1 \2', normalized)
        
        # 5. Punctuation recovery (spacing after commas, colons)
        normalized = re.sub(r'([,:;])([a-zA-Z\d])', r'\1 \2', normalized)
        
        # 6. Collapse multiple spaces
        normalized = re.sub(r'\s+', ' ', normalized).strip()
        
        return normalized
