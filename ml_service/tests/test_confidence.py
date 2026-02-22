import pytest
from engine.confidence_scorer import ConfidenceScorer
from schemas.input_schema import LabValue

def test_confidence_strong_sources():
    scorer = ConfidenceScorer()
    
    # 5 strong sources
    rag_context = [
        {"evidence_strength": "Strong", "source_name": "ICMR Guidelines"},
        {"evidence_strength": "Strong", "source_name": "WHO Report"},
        {"evidence_strength": "Strong", "source_name": "AHA Journal"},
        {"evidence_strength": "Strong", "source_name": "PubMed Article"},
        {"evidence_strength": "Strong", "source_name": "KDIGO Notes"},
    ]
    lab_vals = [LabValue(test_name="HbA1c", value=6.5, unit="%")]
    exp = "This may indicate diabetes based on HbA1c."
    
    res = scorer.compute_confidence(rag_context, exp, lab_vals)
    assert res['score'] >= 85
    assert res['label'] == 'High'
    assert res['doctor_review_recommended'] is False

def test_confidence_zero_sources():
    scorer = ConfidenceScorer()
    
    rag_context = []
    lab_vals = [LabValue(test_name="HbA1c", value=6.5, unit="%")]
    exp = "This definitely proves you have diabetes."
    
    res = scorer.compute_confidence(rag_context, exp, lab_vals)
    assert res['score'] < 50
    assert res['label'] == 'Insufficient'
    assert res['doctor_review_recommended'] is True
