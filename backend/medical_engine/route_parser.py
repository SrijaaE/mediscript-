import re
import json
from pathlib import Path
from typing import Tuple

class RouteParser:
    def __init__(self):
        self.abbreviations = {}
        db_path = Path(__file__).parent.parent / "database" / "abbreviations.json"
        try:
            with open(db_path, "r", encoding="utf-8") as f:
                self.abbreviations = json.load(f)
        except FileNotFoundError:
            pass

        self.route_keys = {"PO"}

    def extract_and_remove(self, text: str) -> Tuple[str, str]:
        if not text:
            return "", text

        # 1. Regex Match for explicit routes
        pattern = r'\b(Oral|IV|IM|Topical|Nasal|Eye Drops?|Ear Drops?|Syrup|Injection|Cream|Gel|Ointment|Subcutaneous|SC)\b'
        
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            route = match.group(0).strip()
            remaining_text = text[:match.start()] + " " + text[match.end():]
            return route.title(), re.sub(r'\s+', ' ', remaining_text).strip()

        # 2. Dictionary Match
        words = text.split()
        for i, word in enumerate(words):
            clean_word = word.strip(".,()").upper()
            if clean_word in self.route_keys:
                route_expansion = self.abbreviations[clean_word]
                del words[i]
                remaining_text = " ".join(words)
                return route_expansion, remaining_text
                
        return "", text
