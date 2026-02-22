from schemas.output_schema import ActionStep
from core.logger import get_logger

logger = get_logger(__name__)

class ActionPlanGenerator:
    def generate_action_plan(self, risk_level: str, risk_flags: list, confidence_score: int) -> list[ActionStep]:
        try:
            steps = []
            
            # 1. Base templates by risk level
            if risk_level == 'CRITICAL':
                steps.append(ActionStep(category='IMMEDIATE', instruction="Seek emergency medical attention or visit your nearest hospital urgently.", priority=1))
                steps.append(ActionStep(category='IMMEDIATE', instruction="Do not wait. Show this report to a doctor today.", priority=2))
            elif risk_level == 'HIGH':
                steps.append(ActionStep(category='IMMEDIATE', instruction="Book an appointment with your doctor within the next 24-48 hours.", priority=1))
                steps.append(ActionStep(category='MONITORING', instruction="Do not modify medications or diet without consulting a doctor.", priority=3))
            elif risk_level == 'MODERATE':
                steps.append(ActionStep(category='FOLLOW_UP', instruction="Schedule a follow-up appointment with your doctor within 2 weeks.", priority=3))
                steps.append(ActionStep(category='MONITORING', instruction="Track any new or worsening symptoms and report them to your doctor.", priority=4))
                steps.append(ActionStep(category='LIFESTYLE', instruction="Maintain a balanced diet, regular sleep schedule, and adequate hydration.", priority=5))
            
            # LOW/ALL risk levels include these generic positive steps
            steps.append(ActionStep(category='FOLLOW_UP', instruction="Continue regular health check-ups as recommended by your doctor.", priority=6))
            steps.append(ActionStep(category='LIFESTYLE', instruction="Maintain a healthy lifestyle with balanced nutrition and regular exercise.", priority=7))
            steps.append(ActionStep(category='FOLLOW_UP', instruction="Bring this AI analysis report to your next doctor appointment for discussion.", priority=6))
            
            # 2. Confidence fallback
            if confidence_score < 70:
                steps.append(ActionStep(
                    category='IMMEDIATE', 
                    instruction="Request a doctor review of this analysis before acting on any findings.", 
                    priority=2
                ))

            # 3. Sort by priority (1 is highest, etc)
            # Optional: Deduplicate if needed
            unique_steps = []
            seen = set()
            for s in sorted(steps, key=lambda x: x.priority):
                if s.instruction not in seen:
                    unique_steps.append(s)
                    seen.add(s.instruction)

            return unique_steps
            
        except Exception as e:
            logger.error(f"Error generating action plan: {e}", exc_info=True)
            return [
                ActionStep(
                    category='IMMEDIATE',
                    instruction="Discuss these results with a healthcare provider to ensure safe next steps.",
                    priority=1
                )
            ]
