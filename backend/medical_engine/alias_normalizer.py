from .knowledge_base_service import KnowledgeBaseService

class AliasNormalizer:
    def __init__(self):
        self.kb_service = KnowledgeBaseService()

    def normalize(self, candidate_text: str) -> str:
        """
        Attempts an O(1) dictionary lookup against all known aliases, brands, and common OCR errors.
        Returns the canonical generic name if found, else returns None.
        """
        if not candidate_text:
            return None
            
        clean_text = candidate_text.strip().upper()
        # The service resolves surface form -> generic name instantly
        return self.kb_service.resolve_surface_form(clean_text)
