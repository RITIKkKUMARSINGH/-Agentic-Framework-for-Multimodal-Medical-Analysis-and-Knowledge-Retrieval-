"""Input guardrails for validation and safety."""

import re
from typing import Dict, Any
from src.utils.logger import logger


class InputGuardrail:
    """Validate and moderate input queries."""
    
    def __init__(self):
        """Initialize input guardrail."""
        # Simple PII patterns (can be enhanced with NER models)
        self.pii_patterns = {
            "email": r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            "phone": r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b',
            "ssn": r'\b\d{3}-\d{2}-\d{4}\b',
        }
        
        # Prohibited content keywords (basic)
        self.prohibited_keywords = [
            "suicide", "self-harm", "kill myself"
        ]
        
        logger.info("Initialized InputGuardrail")
    
    def validate(self, query: str) -> Dict[str, Any]:
        """Validate input query."""
        try:
            validation_result = {
                "is_valid": True,
                "warnings": [],
                "errors": [],
                "contains_pii": False,
                "sanitized_query": query
            }
            
            # Check for empty query
            if not query or len(query.strip()) < 3:
                validation_result["is_valid"] = False
                validation_result["errors"].append("Query is too short or empty")
                return validation_result
            
            # Check for PII
            pii_found = self._check_pii(query)
            if pii_found:
                validation_result["contains_pii"] = True
                validation_result["warnings"].append(
                    f"Potential PII detected: {', '.join(pii_found)}"
                )
            
            # Check for prohibited content
            prohibited = self._check_prohibited_content(query)
            if prohibited:
                validation_result["warnings"].append(
                    "Query contains sensitive content related to mental health. "
                    "If you are experiencing a crisis, please contact emergency services (911) "
                    "or the 988 Suicide and Crisis Lifeline."
                )
            
            # Check for excessively long queries
            if len(query) > 1000:
                validation_result["warnings"].append("Query is very long and may be truncated")
            
            # Basic sanitization
            sanitized = self._sanitize(query)
            validation_result["sanitized_query"] = sanitized
            
            logger.debug(f"Input validation result: {validation_result['is_valid']}")
            return validation_result
        
        except Exception as e:
            logger.error(f"Error in input validation: {e}")
            return {
                "is_valid": False,
                "warnings": [],
                "errors": [f"Validation error: {str(e)}"],
                "contains_pii": False,
                "sanitized_query": query
            }
    
    def _check_pii(self, text: str) -> list:
        """Check for PII in text."""
        found_pii = []
        for pii_type, pattern in self.pii_patterns.items():
            if re.search(pattern, text):
                found_pii.append(pii_type)
        return found_pii
    
    def _check_prohibited_content(self, text: str) -> bool:
        """Check for prohibited content."""
        text_lower = text.lower()
        for keyword in self.prohibited_keywords:
            if keyword in text_lower:
                return True
        return False
    
    def _sanitize(self, text: str) -> str:
        """Basic text sanitization."""
        # Remove extra whitespace
        sanitized = " ".join(text.split())
        # Remove potential injection patterns
        sanitized = re.sub(r'[<>]', '', sanitized)
        return sanitized


# Global instance
input_guardrail = InputGuardrail()
