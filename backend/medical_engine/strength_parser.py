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
            
        # Matches numbers (including OCR letter-typos) followed optionally by space, then units: mg, ml, mcg, g, l, %, iu, u, or nq (typo for mg). The number part is optional to catch standalone units.
        pattern = r'\b([0-9OQloISZz]+(?:\.[0-9OQloISZz]+)?)?\s*(mg|ml|mcg|g|l|%|iu|u|nq)\b'
        
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            value_part = match.group(1).replace(' ', '') if match.group(1) else ""
            unit_part = match.group(2).lower().replace(' ', '')
            
            # Normalize common OCR unit typo
            if unit_part == 'nq':
                unit_part = 'mg'
                
            # Normalize OCR letter-to-digit typos in the value part
            typo_map = {'O': '0', 'Q': '0', 'o': '0', 'l': '1', 'I': '1', 'S': '5', 'Z': '2', 'z': '2'}
            normalized_value = ''
            for char in value_part:
                normalized_value += typo_map.get(char, char)
                
            strength = normalized_value + unit_part
            
            # Remove the matched portion from the text
            remaining_text = text[:match.start()] + " " + text[match.end():]
            return strength, re.sub(r'\s+', ' ', remaining_text).strip()
            
        return "", text
