import json
from pathlib import Path

class AliasNormalizer:
    def __init__(self):
        self.knowledge_base = {}
        self.exact_map = {}
        
        db_path = Path(__file__).parent.parent / "database" / "medical_knowledge_base.json"
        try:
            with open(db_path, "r", encoding="utf-8") as f:
                self.knowledge_base = json.load(f)
                
            # Pre-compute exact matching map (O(1) lookups)
            for key, data in self.knowledge_base.items():
                generic = data.get("generic_name", key)
                
                # Map the key itself
                self.exact_map[key.upper()] = generic
                
                # Map generic name
                if generic:
                    self.exact_map[generic.upper()] = generic
                
                # Map brands
                for brand in data.get("brands", []):
                    self.exact_map[brand.upper()] = generic
                    
                # Map aliases
                for alias in data.get("aliases", []):
                    self.exact_map[alias.upper()] = generic
                    
                # Map OCR errors
                for error in data.get("ocr_errors", []):
                    self.exact_map[error.upper()] = generic
                    
        except FileNotFoundError:
            pass

    def normalize(self, candidate_text: str) -> str:
        """
        Attempts an O(1) dictionary lookup against all known aliases, brands, and common OCR errors.
        Returns the canonical generic name if found, else returns None.
        """
        if not candidate_text:
            return None
            
        clean_text = candidate_text.strip().upper()
        if clean_text in self.exact_map:
            return self.exact_map[clean_text]
            
        return None
