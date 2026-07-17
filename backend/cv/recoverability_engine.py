import re

class RecoverabilityEngine:
    """
    Module 5: Recoverability Engine
    Estimates whether the OCR output is structurally viable before attempting 
    to validate it against the Knowledge Base. 
    Prevents hallucinated matches from Garbage OCR (e.g., 'W_', 'Hhh', 'Ku Vu').
    """
    
    # White list of vital 1-2 letter clinical acronyms to preserve
    WHITELIST = {"IV", "PO", "BD", "OD", "IM", "SC", "OU", "OS", "XR", "ER", "SR", "PR", "Q", "H"}

    @staticmethod
    def assess_recoverability(text: str) -> str:
        """
        Returns one of: 'RECOVERABLE', 'PARTIALLY_RECOVERABLE', 'NON_RECOVERABLE'
        """
        if not text:
            return "NON_RECOVERABLE"
            
        clean_text = text.strip()
        
        # 1. Whitelist bypass
        if clean_text.upper() in RecoverabilityEngine.WHITELIST:
            return "RECOVERABLE"
        
        # 2. Too short
        if len(clean_text) < 3:
            return "NON_RECOVERABLE"
            
        # 2. Garbage characters ratio
        # If the text is heavily populated with underscores, slashes, and non-alphanumeric noise
        alphanumeric_count = sum(c.isalnum() for c in clean_text)
        total_chars = len(clean_text)
        
        if alphanumeric_count / total_chars < 0.3:
            return "NON_RECOVERABLE"
            
        # 3. Repeated consonant strings without vowels (e.g., "Hhh", "Sshh")
        # Find longest sequence of consonants
        consonants = re.findall(r'[bcdfghjklmnpqrstvwxyzBCDFGHJKLMNPQRSTVWXYZ]+', clean_text)
        if consonants:
            longest_consonant_chain = max(len(c) for c in consonants)
            if longest_consonant_chain >= 4 and len(clean_text) <= 5:
                return "NON_RECOVERABLE"
                
        # 4. Repeating identical characters (e.g., "W_", "XXXX")
        if re.search(r'(.)\1{3,}', clean_text): # 4 of the same char in a row
            return "NON_RECOVERABLE"
            
        # 5. Heavy punctuation but enough alphanumeric (Partially Recoverable)
        if alphanumeric_count / total_chars < 0.6:
            return "PARTIALLY_RECOVERABLE"
            
        return "RECOVERABLE"
