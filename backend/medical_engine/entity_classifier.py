import re

class EntityClassifier:
    """
    Classifies a raw string to determine if it is a plausible medicine candidate.
    Discards pure noise (e.g., punctuation, solitary numbers, single non-alphabet characters).
    """
    @staticmethod
    def is_plausible_medicine(text: str) -> bool:
        if not text:
            return False
            
        clean_text = text.strip()
        
        # Too short to be a medicine (unless it's an acronym in alias DB, but we handle that upstream)
        # Actually, let's keep it >= 2 characters. "A" is not a medicine.
        if len(clean_text) < 2:
            return False
            
        # Must contain at least one vowel (or 'y') to be a pronounceable drug name
        # Some acronyms might not have vowels (e.g., "PCM"), but they are usually >= 3 chars.
        if not re.search(r'[aeiouy]', clean_text, re.IGNORECASE) and len(clean_text) < 3:
            return False
            
        # Must have at least one alphabet character
        if not re.search(r'[a-zA-Z]', clean_text):
            return False
            
        # Blacklist common non-medicine header terms & doctor credentials (including OCR typos like 'Dt', 'MOBSMD')
        blacklist_pattern = r'(?i)(\bdr\.?\b|\bdt\.?\b|\bdoc(tor)?\b|\bm[bo]bs\b|\bmd\b|\bm\.d\.\b|\bms\b|\bbams\b|\bbhms\b|\bdnb\b|clinic|hospital|pharma|\breg\b|\bdate\b|\bname\b|\bage\b|\bsex\b|mbbsmd|mobsmd)'
        if re.search(blacklist_pattern, clean_text):
            return False
            
        return True
