import re
import json
from pathlib import Path
from typing import Tuple

class FrequencyParser:
    def __init__(self):
        self.abbreviations = {}
        db_path = Path(__file__).parent.parent / "database" / "abbreviations.json"
        try:
            with open(db_path, "r", encoding="utf-8") as f:
                self.abbreviations = json.load(f)
        except FileNotFoundError:
            pass

        # Frequencies expected in abbreviations
        self.freq_keys = {"OD", "BD", "BID", "TDS", "TID", "QID", "Q4H", "Q6H"}

    def extract_and_remove(self, text: str) -> Tuple[str, str]:
        if not text:
            return "", text

        # 1. Regex Match for patterns like 1-0-1, 1 1 1, 1 - 1 - 1, Every 6 hours, Twice Daily
        regex_patterns = [
            r'\b[012]\s*[-_/\\]?\s*[012]\s*[-_/\\]?\s*[012]\b',                     # 1-0-1, 1 1 1
            r'\b[012]\s*[-_/\\]?\s*[012]\s*[-_/\\]?\s*[012]\s*[-_/\\]?\s*[012]\b',  # 1-0-1-0
            r'\bevery\s+\d+\s+hours?\b',              # every 6 hours
            r'\b(?:once|twice|three times|four times)\s+(?:a\s+day|daily)\b' # twice daily
        ]
        
        for pattern in regex_patterns:
            match = re.search(pattern, text, flags=re.IGNORECASE)
            if match:
                freq = match.group(0).strip()
                remaining_text = text[:match.start()] + " " + text[match.end():]
                
                # Normalize digit-based frequencies (e.g., "10-1", "1 0 1", "111" -> "1-0-1")
                # If freq is composed entirely of digits and separators:
                digits = re.findall(r'[012]', freq)
                if re.match(r'^[012\s\-_/\\]+$', freq) and 3 <= len(digits) <= 4:
                    freq = "-".join(digits)
                else:
                    freq = freq.title()
                    
                return freq, re.sub(r'\s+', ' ', remaining_text).strip()

        # 2. Dictionary Match
        words = text.split()
        for i, word in enumerate(words):
            clean_word = word.strip(".,()").upper()
            if clean_word in self.freq_keys:
                freq_expansion = self.abbreviations[clean_word]
                # Remove word
                del words[i]
                remaining_text = " ".join(words)
                return freq_expansion, remaining_text
                
        return "", text
