from core.config import settings
from core.logger import get_logger

logger = get_logger(__name__)

class ConfidenceScorer:
    def compute_confidence(self, rag_context: list[dict], explanation: str, lab_values: list) -> dict:
        try:
            score = 0
            breakdown = {}
            
            # 1. Evidence Coverage (30 points)
            strong_sources = sum(1 for chunk in rag_context if chunk.get('evidence_strength') == 'Strong')
            if strong_sources >= 5:
                ev_score = 30
            elif strong_sources >= 3:
                ev_score = 20
            elif strong_sources >= 1:
                ev_score = 10
            else:
                ev_score = 0
            score += ev_score
            breakdown['evidence_coverage'] = ev_score
            
            # 2. Source Authority (25 points)
            auth_score = 0
            if rag_context:
                high_auth_keywords = ['icmr', 'who', 'aha', 'kdigo', 'pubmed']
                auth_count = sum(1 for chunk in rag_context if any(k in str(chunk.get('source_name', '')).lower() for k in high_auth_keywords))
                
                if auth_count == len(rag_context) and len(rag_context) > 0:
                    auth_score = 25
                elif auth_count > 0:
                    auth_score = 15
                else:
                    auth_score = 5
            score += auth_score
            breakdown['source_authority'] = auth_score
            
            # 3. Lab Value Coverage (25 points)
            lab_score = 0
            if lab_values:
                covered_labs = 0
                explanation_lower = explanation.lower()
                for lab in lab_values:
                    if lab.test_name.lower() in explanation_lower:
                        covered_labs += 1
                coverage_ratio = covered_labs / len(lab_values)
                lab_score = int(coverage_ratio * 25)
            else:
                lab_score = 25 # Perfect if no missing lab context
            score += lab_score
            breakdown['lab_value_coverage'] = lab_score
            
            # 4. Semantic Consistency (20 points)
            sem_score = 0
            if explanation:
                hedging_keywords = ['may', 'could', 'associated', 'suggests', 'possible', 'might']
                auth_language = ['definitely', 'proves', 'is diagnostic', 'confirms']
                
                hedge_count = sum(1 for k in hedging_keywords if k in explanation.lower())
                auth_count = sum(1 for k in auth_language if k in explanation.lower())
                
                if hedge_count > 0 and auth_count == 0:
                    sem_score = 20
                elif hedge_count > 0 and auth_count > 0:
                    sem_score = 10
                elif auth_count > 0:
                    sem_score = 0 # Penalty for overconfidence
                else:
                    sem_score = 15
            score += sem_score
            breakdown['semantic_consistency'] = sem_score
            
            # Map score to label
            if score >= 85:
                label = 'High'
            elif score >= 70:
                label = 'Moderate'
            elif score >= 50:
                label = 'Low'
            else:
                label = 'Insufficient'
                
            return {
                "score": score,
                "label": label,
                "breakdown": breakdown,
                "doctor_review_recommended": score < settings.DOCTOR_REVIEW_THRESHOLD
            }
        except Exception as e:
            logger.error(f"Error computing confidence score: {e}", exc_info=True)
            return {
                "score": 0,
                "label": "Insufficient",
                "breakdown": {},
                "doctor_review_recommended": True
            }
