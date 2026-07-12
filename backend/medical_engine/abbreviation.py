import json
from pathlib import Path

# Load abbreviations globally to avoid file I/O overhead on every request
ABBREVIATION_FILE = Path(__file__).parent.parent / "database" / "abbreviations.json"
try:
    with open(ABBREVIATION_FILE, "r", encoding="utf-8") as f:
        ABBREVIATIONS = json.load(f)
except FileNotFoundError:
    ABBREVIATIONS = {}

def expand_abbreviation(text: str) -> str:
    """
    Expands standard medical abbreviations.
    Checks the exact uppercase token.
    """
    if not text:
        return text
        
    words = text.split()
    expanded_words = []
    
    for word in words:
        clean_word = word.strip(".,;")
        upper_word = clean_word.upper()
        if upper_word in ABBREVIATIONS:
            # Replace the word with its expansion, but maintain original punctuation if needed
            expanded_words.append(ABBREVIATIONS[upper_word])
        else:
            expanded_words.append(word)
            
    return " ".join(expanded_words)
