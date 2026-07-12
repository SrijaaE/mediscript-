import re

class MedicineParser:
    @staticmethod
    def extract_candidate(text: str) -> str:
        """
        Cleans the remaining string after the entity cascade to produce a clean 
        medicine name candidate for RapidFuzz validation.
        """
        if not text:
            return ""
            
        # Remove noisy symbols except hyphens (e.g. Co-amoxiclav)
        text = re.sub(r'[^\w\s\-]', ' ', text)
        
        # Handle fused OCR typos like 'TabOmeprazole' where the prefix is attached to the medicine.
        # We only strip if it's at the start and followed by an UPPERCASE letter, so we don't corrupt 'Capsaicin'.
        prefixes = r'(Tablet|Capsule|Syrup|Injection|Drops|Tab|Cap|Syp|Inj|Drop|Rx|tablet|capsule|syrup|injection|drops|tab|cap|syp|inj|drop|rx|TAB|CAP|SYP|INJ)'
        text = re.sub(r'^\s*' + prefixes + r'\.?([A-Z])', r'\2', text)
        
        # Remove common prescription prefixes that confuse fuzzy matching
        # Must be a whole word, or followed by a period or space, to avoid stripping 'Cap' from 'Capsaicin'
        text = re.sub(r'\b(Tablet|Capsule|Syrup|Injection|Drops|Tab|Cap|Syp|Inj|Drop|Rx|Dr|MBBS|MD)\b\.?', ' ', text, flags=re.IGNORECASE)
        
        # Remove standalone numbers or isolated letters (often OCR garbage)
        # However, be careful not to remove letters like 'C' in 'Vitamin C'
        # Vitamin C is usually 'Vitamin C', we keep single uppercase letters if they are common
        text = re.sub(r'\b\d+\b', ' ', text)
        
        # Remove extra whitespace
        return re.sub(r'\s+', ' ', text).strip()
