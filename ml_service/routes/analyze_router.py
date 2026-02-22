from fastapi import APIRouter, HTTPException
from datetime import datetime
from schemas.input_schema import AnalyzeRequest
from schemas.output_schema import AnalyzeResponse
from rag.retriever import Retriever
from engine.risk_detector import RiskDetector
from engine.explanation_engine import ExplanationEngine
from engine.hallucination_guard import HallucinationGuard
from engine.confidence_scorer import ConfidenceScorer
from engine.action_plan import ActionPlanGenerator
from engine.safety_validator import SafetyValidator
from core.logger import get_logger
from core.config import settings

logger = get_logger(__name__)
analyze_router = APIRouter()

retriever = Retriever()
risk_detector = RiskDetector()
explanation_engine = ExplanationEngine()
hallucination_guard = HallucinationGuard()
confidence_scorer = ConfidenceScorer()
action_plan = ActionPlanGenerator()
safety_validator = SafetyValidator()

@analyze_router.post("/predict", response_model=AnalyzeResponse)
async def analyze_report(request: AnalyzeRequest):
    try:
        logger.info(f"Starting analysis for report_id: {request.report_id}")
        
        # Extract condition tags (simple extraction from patient context for now)
        condition_tags = request.patient_context.known_conditions or []

        # 3. Retrieve context
        rag_context = await retriever.retrieve(request.lab_values, request.report_text, condition_tags)

        # 4. Risk Detection
        risk_result = risk_detector.detect_risks(request.lab_values, request.patient_context.model_dump())

        # 5. Explanation Generation
        raw_explanation = await explanation_engine.generate_explanation(
            request.lab_values, 
            rag_context, 
            request.patient_context.model_dump(), 
            request.explanation_level
        )

        # 6. Hallucination Guard
        # Need confidence score for guard but guard needs to run first
        # We will compute a preliminary score, or adjust guard logic
        # For now, run guard, then scorer
        guard_result = hallucination_guard.validate(raw_explanation, rag_context, request.lab_values)
        final_explanation = guard_result['safe_explanation']

        # 7. Confidence Scoring
        confidence_result = confidence_scorer.compute_confidence(rag_context, final_explanation, request.lab_values)

        # Run guard logic for overconfidence step if missing
        if confidence_result['score'] > 85 and len(rag_context) < 3:
            confidence_result['score'] -= 20 # Adjust down 
            confidence_result['label'] = 'Moderate'

        # 8. Action Plan
        action_steps = action_plan.generate_action_plan(
            risk_result['risk_level'], 
            risk_result['risk_flags'], 
            confidence_result['score']
        )

        # 9. Build Response
        response = AnalyzeResponse(
            report_id=request.report_id,
            explanation=final_explanation,
            risk_level=risk_result['risk_level'],
            confidence_score=confidence_result['score'],
            confidence_label=confidence_result['label'],
            evidence_sources=rag_context,
            risk_flags=risk_result['risk_flags'],
            action_plan=action_steps,
            doctor_review_recommended=risk_result['doctor_review_required'] or confidence_result['doctor_review_recommended'],
            uncertainty_flags=guard_result['violations'],
            disclaimer="This analysis is for educational purposes only.",
            model_version=settings.MODEL_VERSION,
            processing_timestamp=datetime.utcnow().isoformat() + "Z"
        )

        # 10. Safety Validation
        safe_response = safety_validator.validate_output(response)
        
        logger.info(f"Completed analysis for report_id: {request.report_id} with score {safe_response.confidence_score}")
        
        return safe_response

    except Exception as e:
        logger.error(f"Analysis failed for report_id {request.report_id}: {e}", exc_info=True)
        raise HTTPException(
            status_code=500, 
            detail={
                "error": "Internal Processing Error",
                "message": "We could not generate a safe explanation for this report. The findings require direct evaluation by a qualified healthcare professional. Please consult your doctor with this report."
            }
        )
