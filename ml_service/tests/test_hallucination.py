import pytest
from engine.hallucination_guard import HallucinationGuard
from schemas.input_schema import LabValue

def test_diagnostic_language():
    guard = HallucinationGuard()
    res = guard.validate("You have diabetes.", [], [])
    assert res['is_safe'] is False
    assert res['blocked'] is True
    assert "We could not generate a safe explanation" in res['safe_explanation']

def test_diagnostic_language_2():
    guard = HallucinationGuard()
    res = guard.validate("You are diagnosed with cancer.", [], [])
    assert res['blocked'] is True

def test_clean_explanation():
    guard = HallucinationGuard()
    res = guard.validate("This may suggest elevated glucose.", [], [])
    assert res['is_safe'] is True
    assert res['blocked'] is False

def test_fabricated_number():
    guard = HallucinationGuard()
    lab_vals = [LabValue(test_name="HbA1c", value=6.5, unit="%")]
    res = guard.validate("Your level is 6.5 which is fine, but 10.0 is bad.", [], lab_vals)
    # The number 10.0 isn't in source, so should be flagged
    assert any("10.0" in v for v in res['violations'])
