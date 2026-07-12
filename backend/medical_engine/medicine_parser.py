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
        
        # Remove common prescription prefixes that confuse fuzzy matching
        # Note: We omit the trailing \b so it can strip 'Tab' from 'TabPantoprazole'
        text = re.sub(r'\b(Tablet|Capsule|Syrup|Injection|Drops|Tab|Cap|Syp|Inj|Drop|Rx|Dr|MBBS|MD)\.?', ' ', text, flags=re.IGNORECASE)
        
        # Remove standalone numbers or isolated letters (often OCR garbage)
        # However, be careful not to remove letters like 'C' in 'Vitamin C'
        # Vitamin C is usually 'Vitamin C', we keep single uppercase letters if they are common
        text = re.sub(r'\b\d+\b', ' ', text)
        
        # Remove extra whitespace
        return re.sub(r'\s+', ' ', text).strip()
