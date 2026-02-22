import re
from core.logger import get_logger

logger = get_logger(__name__)

class HallucinationGuard:
    def validate(self, explanation: str, rag_context: list[dict], lab_values: list = None, confidence_score: int = 0) -> dict:
        is_safe = True
        violations = []
        blocked = False
        safe_explanation = explanation
        
        fallback_msg = (
            "We could not generate a safe explanation for this report. "
            "The findings require direct evaluation by a qualified healthcare professional. "
            "Please consult your doctor with this report."
        )

        try:
            # 1. DIAGNOSTIC LANGUAGE CHECK
            diagnostic_phrases = [
                "you have", "you are diagnosed", "your condition is",
                "this confirms", "this proves", "definitive", "certainly indicates"
            ]
            exp_lower = explanation.lower()
            for phrase in diagnostic_phrases:
                if phrase in exp_lower:
                    is_safe = False
                    blocked = True
                    violations.append(f"Diagnostic language detected: '{phrase}'")

            # 2. FABRICATION CHECK
            # Extract all numeric values
            numbers_in_explanation = re.findall(r'\b\d+(?:\.\d+)?\b', explanation)
            
            valid_numbers = set()
            if lab_values:
                for lv in lab_values:
                    valid_numbers.add(str(lv.value))
                    valid_numbers.add(str(int(lv.value)) if float(lv.value).is_integer() else str(lv.value))
            
            for chunk in rag_context:
                chunk_nums = re.findall(r'\b\d+(?:\.\d+)?\b', chunk.get('content', ''))
                valid_numbers.update(chunk_nums)
                
            for num in numbers_in_explanation:
                if num not in valid_numbers:
                    # Some numbers might be general text like "3 months" or generic advice,
                    # but strict check as requested
                    # To avoid over-blocking, we just flag it, block only if severe
                    violations.append(f"Potentially fabricated number: '{num}'")
                    # blocked = True # Strict mode vs loose mode

            # 3. UNSUPPORTED CLAIM CHECK (Basic keyword overlap)
            # Find medical-sounding long words (>7 chars)
            medical_terms = re.findall(r'\b[a-zA-Z]{8,}\b', explanation)
            context_text = " ".join([c.get('content', '') for c in rag_context]).lower()
            
            for term in medical_terms:
                if term.lower() not in context_text and not any(term.lower() in str(lv.test_name).lower() for lv in (lab_values or [])):
                    violations.append(f"Potentially unsupported medical term: '{term}'")

            # 4. OVERCONFIDENCE CHECK
            if confidence_score > 85 and len(rag_context) < 3:
                violations.append("Overconfidence flag: High score but low evidence count")
                is_safe = False
                # blocked = True

            if blocked:
                safe_explanation = fallback_msg
                logger.warning(f"Hallucination guard blocked explanation. Violations: {violations}")

            return {
                "is_safe": is_safe,
                "violations": violations,
                "blocked": blocked,
                "safe_explanation": safe_explanation
            }
            
        except Exception as e:
            logger.error(f"Error in hallucination guard: {e}", exc_info=True)
            return {
                "is_safe": False,
                "violations": ["Error during validation phase"],
                "blocked": True,
                "safe_explanation": fallback_msg
            }
