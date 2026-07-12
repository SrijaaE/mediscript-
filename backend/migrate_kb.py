import json
from pathlib import Path
import re

db_dir = Path(__file__).parent / "database"
entities_file = db_dir / "medical_entities.json"
kb_file = db_dir / "medical_knowledge_base.json"

# Load existing
try:
    with open(entities_file, "r", encoding="utf-8") as f:
        entities = json.load(f)
except FileNotFoundError:
    entities = {}

try:
    with open(kb_file, "r", encoding="utf-8") as f:
        kb = json.load(f)
except FileNotFoundError:
    kb = {}

# Blacklisted terms that shouldn't be promoted to medicines
BLACKLIST = [
    "top", "tab", "cap", "tablet", "blood", "plus", "???", "5% dns", "capsule", 
    "syp", "syrup", "inj", "injection", "drop", "drops", "ointment", "cream", "gel",
    "dr", "mbbs", "md", "clinic", "hospital", "pharma", "reg", "date", "name", "age", "sex", "male", "female"
]

def is_valid_medicine(name: str) -> bool:
    clean = name.strip().lower()
    if not clean: return False
    if len(clean) < 3: return False
    if not re.search(r'[a-z]', clean): return False
    
    # Check blacklist
    for bad in BLACKLIST:
        if bad in clean:
            return False
            
    # Some quick regex to reject pure garbage
    if re.search(r'[\?\.%]', clean):
        return False
        
    return True

restored_count = 0
for key, value in list(entities.items()):
    if is_valid_medicine(key):
        # Upgrade to full KB entry
        kb[key] = {
            "generic_name": key.title(),
            "aliases": [],
            "brands": [],
            "ocr_errors": [],
            "forms": [],
            "strengths": [],
            "dose_min": None,
            "dose_max": None,
            "dose_unit": ""
        }
        del entities[key]
        restored_count += 1

print(f"Restored {restored_count} medicines to Knowledge Base.")

with open(kb_file, "w", encoding="utf-8") as f:
    json.dump(kb, f, indent=4)
    
with open(entities_file, "w", encoding="utf-8") as f:
    json.dump(entities, f, indent=4)
