from .strength_parser import StrengthParser
from .dosage_parser import DosageParser
from .frequency_parser import FrequencyParser
from .duration_parser import DurationParser
from .route_parser import RouteParser
from .normalization import OCRNormalizer
from .instruction_parser import InstructionParser
from .medicine_parser import MedicineParser

class TokenEngine:
    def __init__(self):
        self.freq_parser = FrequencyParser()
        self.route_parser = RouteParser()
        self.inst_parser = InstructionParser()
        self.strength_parser = StrengthParser()
        self.dosage_parser = DosageParser()
        self.duration_parser = DurationParser()
        self.med_parser = MedicineParser()

    def tokenize(self, ocr_text: str) -> dict:
        """
        Executes the Token Striping Cascade.
        Each parser finds its entity, extracts it, and removes it from the string.
        What remains is cleaned to become the Medicine Candidate.
        """
        remaining = OCRNormalizer.normalize(ocr_text)
        remaining_original = remaining
        
        # Extract in order of distinctness to avoid overlap
        strength, remaining = self.strength_parser.extract_and_remove(remaining)
        dosage, remaining = self.dosage_parser.extract_and_remove(remaining)
        route, remaining = self.route_parser.extract_and_remove(remaining)
        frequency, remaining = self.freq_parser.extract_and_remove(remaining)
        duration, remaining = self.duration_parser.extract_and_remove(remaining)
        instruction, remaining = self.inst_parser.extract_and_remove(remaining)
        
        medicine_candidate = self.med_parser.extract_candidate(remaining)
        
        # Calculate parser confidence
        # A good parse means we extracted a non-empty medicine candidate
        parser_conf = 1.0
            
        return {
            "instruction": instruction,
            "route": route,
            "duration": duration,
            "frequency": frequency,
            "dosage": dosage,
            "strength": strength,
            "medicine_candidate": medicine_candidate,
            "parser_confidence": parser_conf,
            "normalized_text": remaining_original
        }
