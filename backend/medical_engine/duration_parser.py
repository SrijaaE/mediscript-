import re
from typing import Tuple

class DurationParser:
    @staticmethod
    def extract_and_remove(text: str) -> Tuple[str, str]:
        """
        Extracts duration like '5 Days', '2 Weeks', '1 Month', 'Till Finish'
        """
        if not text:
            return "", text
            
        patterns = [
            r'\b\d+\s*(?:day|week|month)s?\b',
            r'\btill\s+finish\b',
            r'\bcontinue\b'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, flags=re.IGNORECASE)
            if match:
                duration = match.group(0).strip()
                remaining_text = text[:match.start()] + " " + text[match.end():]
                return duration.title(), re.sub(r'\s+', ' ', remaining_text).strip()
                
        return "", text
