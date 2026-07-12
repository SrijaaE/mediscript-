import re
from typing import Tuple

class StrengthParser:
    @staticmethod
    def extract_and_remove(text: str) -> Tuple[str, str]:
        """
        Extracts the strength/concentration of a medicine (e.g. 500mg, 10ml, 2%)
        Returns (extracted_strength, remaining_text)
        """
        if not text:
            return "", text
            
        # Matches numbers followed optionally by space, then units: mg, ml, mcg, g, l, %, iu
        pattern = r'\b(\d+(?:\.\d+)?)\s*(mg|ml|mcg|g|l|%|iu|u)\b'
        
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            strength = match.group(0).strip()
            # Remove the matched portion from the text
            remaining_text = text[:match.start()] + " " + text[match.end():]
            return strength, re.sub(r'\s+', ' ', remaining_text).strip()
            
        return "", text
