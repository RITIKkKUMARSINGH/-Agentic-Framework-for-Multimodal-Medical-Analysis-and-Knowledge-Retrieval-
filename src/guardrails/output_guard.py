"""Output guardrails for safety and compliance."""

from typing import Dict, Any
from src.utils.logger import logger
from src.utils.helpers import format_medical_disclaimer


class OutputGuardrail:
    """Validate and enhance output responses."""
    
    def __init__(self):
        """Initialize output guardrail."""
        # Keywords that trigger medical disclaimer
        self.medical_keywords = [
            "diagnosis", "treatment", "medication", "prescribe",
            "disease", "symptom", "cure", "therapy", "surgery"
        ]
        logger.info("Initialized OutputGuardrail")
    
    def validate_and_enhance(self, answer: str, query: str) -> Dict[str, Any]:
        """Validate and enhance output with disclaimers."""
        try:
            result = {
                "is_safe": True,
                "enhanced_answer": answer,
                "warnings": [],
                "disclaimer_added": False
            }
            
            # Check if answer is empty
            if not answer or len(answer.strip()) < 10:
                result["warnings"].append("Response is too short or empty")
                result["enhanced_answer"] = (
                    "I apologize, but I couldn't generate a complete response. "
                    "Please try rephrasing your question or contact a healthcare professional directly."
                )
                return result
            
            # Check for harmful content indicators
            harmful_indicators = ["kill", "harm yourself", "end your life"]
            answer_lower = answer.lower()
            
            for indicator in harmful_indicators:
                if indicator in answer_lower:
                    result["is_safe"] = False
                    result["warnings"].append("Response contains potentially harmful content")
                    result["enhanced_answer"] = (
                        "I noticed your question involves serious health concerns. "
                        "If you or someone you know is in crisis, please contact: "
                        "Emergency Services (911) or 988 Suicide and Crisis Lifeline. "
                        "For medical questions, please consult a qualified healthcare professional."
                    )
                    return result
            
            # Add medical disclaimer if needed
            if self._needs_medical_disclaimer(answer, query):
                result["enhanced_answer"] = answer + format_medical_disclaimer()
                result["disclaimer_added"] = True
            
            logger.debug(f"Output validation: safe={result['is_safe']}, disclaimer={result['disclaimer_added']}")
            return result
        
        except Exception as e:
            logger.error(f"Error in output validation: {e}")
            return {
                "is_safe": True,
                "enhanced_answer": answer + format_medical_disclaimer(),
                "warnings": [f"Validation error: {str(e)}"],
                "disclaimer_added": True
            }
    
    def _needs_medical_disclaimer(self, answer: str, query: str) -> bool:
        """Determine if medical disclaimer is needed."""
        combined_text = (answer + " " + query).lower()
        
        for keyword in self.medical_keywords:
            if keyword in combined_text:
                return True
        
        return False


# Global instance
output_guardrail = OutputGuardrail()
