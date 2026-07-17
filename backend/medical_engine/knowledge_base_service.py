import json
from pathlib import Path
from typing import Dict, Any, List

class KnowledgeBaseService:
    """
    Centralized service for accessing the structured medical knowledge base and non-drug entities.
    Implements a unified surface form index for rapid fuzzy matching.
    """
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(KnowledgeBaseService, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self):
        db_dir = Path(__file__).parent.parent / "database"
        self.kb_path = db_dir / "medical_knowledge_base.json"
        self.entities_path = db_dir / "medical_entities.json"
        self.ocr_aliases_path = db_dir / "ocr_aliases.json"
        
        self.drugs: Dict[str, Any] = {}
        self.non_drugs: Dict[str, Any] = {}
        self.ocr_aliases: Dict[str, str] = {}
        self.surface_form_map: Dict[str, str] = {}
        
        self.load_data()
        self._build_surface_form_index()

    def load_data(self):
        try:
            with open(self.kb_path, "r", encoding="utf-8") as f:
                self.drugs = json.load(f)
        except FileNotFoundError:
            self.drugs = {}
            
        try:
            with open(self.entities_path, "r", encoding="utf-8") as f:
                self.non_drugs = json.load(f)
        except FileNotFoundError:
            self.non_drugs = {}
            
        try:
            with open(self.ocr_aliases_path, "r", encoding="utf-8") as f:
                self.ocr_aliases = json.load(f)
        except FileNotFoundError:
            self.ocr_aliases = {}

    def _build_surface_form_index(self):
        """
        Builds a unified index mapping ALL surface forms (brands, aliases, OCR errors, generic names)
        back to their canonical generic name.
        """
        self.surface_form_map = {}
        
        for key, data in self.drugs.items():
            generic = data.get("generic_name", key)
            if not generic:
                continue
                
            # Add generic name itself
            self.surface_form_map[generic.upper()] = generic
            self.surface_form_map[key.upper()] = generic
            
            for brand in data.get("brands", []):
                self.surface_form_map[brand.upper()] = generic
                
            for alias in data.get("aliases", []):
                self.surface_form_map[alias.upper()] = generic
                
        # Add dedicated OCR Aliases
        for err, generic in self.ocr_aliases.items():
            self.surface_form_map[err.upper()] = generic

    def get_surface_forms(self) -> List[str]:
        """Returns all searchable strings for RapidFuzz."""
        return list(self.surface_form_map.keys())

    def resolve_surface_form(self, surface_form: str) -> str:
        """Resolves a matched surface form back to the canonical generic name."""
        return self.surface_form_map.get(surface_form.upper())

    def get_drug(self, generic_name: str) -> Dict[str, Any]:
        """Returns the full data for a canonical generic name."""
        if not generic_name: return None
        return self.drugs.get(generic_name.lower())

    def is_non_drug_entity(self, text: str) -> bool:
        """Checks if the text is a known non-drug medical entity."""
        if not text: return False
        return text.lower() in self.non_drugs
