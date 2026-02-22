from schemas.output_schema import AnalyzeResponse, ActionStep
from core.logger import get_logger

logger = get_logger(__name__)

class SafetyValidator:
    def validate_output(self, response: AnalyzeResponse) -> AnalyzeResponse:
        try:
            # 1. DISCLAIMER PRESENT
            disclaimer_str = (
                "This analysis is for educational purposes only "
                "and does not constitute medical advice. Always consult a qualified "
                "healthcare professional."
            )
            
            if not response.disclaimer or "consult" not in response.disclaimer.lower():
                response.disclaimer = response.disclaimer + " " + disclaimer_str if response.disclaimer else disclaimer_str

            # 2. DOCTOR REVIEW FLAG
            if response.risk_level in ['HIGH', 'CRITICAL']:
                response.doctor_review_recommended = True

            # 3. CONFIDENCE FLOOR
            if response.confidence_score < 30:
                if "Very low confidence" not in " ".join(response.uncertainty_flags):
                    response.uncertainty_flags.append(
                        "Very low confidence — this analysis should not be acted upon without "
                        "professional medical evaluation."
                    )
            
            # 4. CRITICAL FLAG ESCALATION
            has_critical = any(f.flag_type and f.flag_type.startswith('CRITICAL') for f in response.risk_flags)
            if has_critical:
                # Insert critical action step at top
                critical_step = ActionStep(
                    category='IMMEDIATE',
                    instruction='Seek medical attention urgently for the critical values detected in this report.',
                    priority=0
                )
                
                # Prepend if not already there
                if not any(step.instruction == critical_step.instruction for step in response.action_plan):
                    response.action_plan.insert(0, critical_step)
                    
            return response
            
        except Exception as e:
            logger.error(f"Error in safety validation phase: {e}", exc_info=True)
            # Add blanket safety mechanisms if this breaks
            response.doctor_review_recommended = True
            response.disclaimer = "This analysis is for educational purposes only. Always consult a doctor."
            return response
