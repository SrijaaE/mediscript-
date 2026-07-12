import re
import json
from pathlib import Path
from typing import Tuple

class InstructionParser:
    def __init__(self):
        self.abbreviations = {}
        db_path = Path(__file__).parent.parent / "database" / "abbreviations.json"
        try:
            with open(db_path, "r", encoding="utf-8") as f:
                self.abbreviations = json.load(f)
        except FileNotFoundError:
            pass

        self.instruction_keys = {"SOS", "PRN", "HS", "AC", "PC", "STAT"}

    def extract_and_remove(self, text: str) -> Tuple[str, str]:
        if not text:
            return "", text

        # 1. Regex Match for explicit instructions
        pattern = r'\b(After Food|Before Food|Empty Stomach|With Water|At Night|Morning|Before Sleep|Shake Well|Do Not Crush)\b'
        
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            inst = match.group(0).strip()
            remaining_text = text[:match.start()] + " " + text[match.end():]
            return inst.title(), re.sub(r'\s+', ' ', remaining_text).strip()

        # 2. Dictionary Match
        words = text.split()
        for i, word in enumerate(words):
            clean_word = word.strip(".,()").upper()
            if clean_word in self.instruction_keys:
                inst_expansion = self.abbreviations[clean_word]
                del words[i]
                remaining_text = " ".join(words)
                return inst_expansion, remaining_text
                
        return "", text
