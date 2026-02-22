import pytest
from panel.panel_fallback import get_fallback_panel
from schemas.panel_schema import PanelResponse, ExpertMessage

def test_fallback_panel_structure():
    fallback = get_fallback_panel()
    
    assert "messages" in fallback
    assert len(fallback["messages"]) == 7
    
    # Synthesizer is at round 3
    synth = fallback["messages"][-1]
    assert synth["expert"] == "synthesizer"
    assert synth["round"] == 3
    assert synth["consensus_score"] == 78
    
    # Ensure all required fields parse successfully via Pydantic model
    # Convert dict to PanelResponse logic (mocking the router behavior)
    messages = []
    for msg in fallback.get("messages", []):
        messages.append(ExpertMessage(**msg))
        
    response = PanelResponse(
        panel_id="test-123",
        messages=messages,
        consensus_score=synth["consensus_score"],
        consensus_summary=synth["consensus_summary"],
        key_disagreements=synth["key_disagreements"],
        disclaimer=fallback["disclaimer"]
    )
    
    assert response.panel_id == "test-123"
    assert len(response.messages) == 7
