import uuid
from fastapi import APIRouter, HTTPException
from schemas.panel_schema import PanelRequest, PanelResponse, ExpertMessage, Citation
from panel.panel_ml import PanelML
from core.logger import get_logger

logger = get_logger(__name__)
panel_router = APIRouter()
panel_ml = PanelML()

# In-memory storage for panels (since ML service has no DB)
# In production, backend should store this
panels_db = {}

@panel_router.post("/panel", response_model=PanelResponse)
async def generate_panel(request: PanelRequest):
    try:
        logger.info(f"Generating panel for report_id: {request.report_id}")
        
        # 1. Retrieve evidence
        rag_context = panel_ml.retrieve_evidence(request.report_summary)
        
        # 2. Run panel
        raw_panel = await panel_ml.run_panel(request, rag_context)
        
        # Build response objects
        messages = []
        for msg in raw_panel.get("messages", []):
            citations = [Citation(**cit) for cit in msg.get("citations", [])]
            expert_msg = ExpertMessage(
                expert=msg.get("expert", "unknown"),
                display_name=msg.get("display_name", "Unknown Expert"),
                round=msg.get("round", 1),
                message=msg.get("message", ""),
                citations=citations,
                consensus_score=msg.get("consensus_score"),
                consensus_summary=msg.get("consensus_summary"),
                key_disagreements=msg.get("key_disagreements")
            )
            messages.append(expert_msg)
            
        panel_id = str(uuid.uuid4())
        
        response = PanelResponse(
            panel_id=panel_id,
            messages=messages,
            consensus_score=raw_panel.get("messages", [])[-1].get("consensus_score", 0),
            consensus_summary=raw_panel.get("messages", [])[-1].get("consensus_summary", ""),
            key_disagreements=raw_panel.get("messages", [])[-1].get("key_disagreements", []),
            disclaimer=raw_panel.get("disclaimer", "This is AI-generated analysis for educational purposes only.")
        )
        
        panels_db[panel_id] = response
        return response

    except Exception as e:
        logger.error(f"Panel endpoint failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to generate opinion panel")

@panel_router.get("/panel/{panel_id}", response_model=PanelResponse)
async def get_panel(panel_id: str):
    if panel_id in panels_db:
        return panels_db[panel_id]
    raise HTTPException(status_code=404, detail="Panel not found")
