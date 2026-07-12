import re
from typing import Tuple

class DosageParser:
    @staticmethod
    def extract_and_remove(text: str) -> Tuple[str, str]:
        """
        Extracts the physical dosage form/amount (e.g., 1 tablet, 2 capsules, 1/2 ampoule)
        Returns (extracted_dosage, remaining_text)
        """
        if not text:
            return "", text
            
        # Matches numbers or Unicode fractions followed by dosage form
        # Forms: tablet, tab, capsule, cap, ampoule, amp, sachet, drop, puff, tsp, tbsp
        pattern = r'\b(\d+(?:\.\d+)?|½|¼|¾|1/2|1/4|3/4)\s*(tablet|tab|capsule|cap|ampoule|amp|sachet|drop|puff|tsp|tbsp)s?\b'
        
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            raw_dosage = match.group(0).strip()
            # Normalize dosage format (remove spaces)
            dosage = re.sub(r'\s+', '', raw_dosage)
            remaining_text = text[:match.start()] + " " + text[match.end():]
            return dosage, re.sub(r'\s+', ' ', remaining_text).strip()
            
        return "", text
