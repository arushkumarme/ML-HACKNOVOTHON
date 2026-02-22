import json
import asyncio
import google.generativeai as genai
from schemas.panel_schema import PanelRequest
from core.config import settings
from core.logger import get_logger
from rag.faiss_index import FaissIndex
from rag.embedder import Embedder
from panel.panel_prompts import PANEL_SYSTEM_PROMPT, build_panel_prompt
from panel.panel_fallback import get_fallback_panel

logger = get_logger(__name__)

class PanelML:
    def __init__(self):
        self.faiss_index = FaissIndex.get_instance()
        self.embedder = Embedder.get_instance()
        genai.configure(api_key=settings.GEMINI_API_KEY)
        self.model = genai.GenerativeModel(
            model_name=settings.GEMINI_MODEL,
            system_instruction=PANEL_SYSTEM_PROMPT,
            generation_config=genai.GenerationConfig(
                temperature=0.4,
                max_output_tokens=2500,
                response_mime_type="application/json"
            )
        )

    def retrieve_evidence(self, report_summary: str) -> list[dict]:
        try:
            # Reuses existing FAISS index (not rebuilding)
            
            queries = [
                report_summary[:500], # The full report summary
                "abnormal labs high risk indicators diseases", # Extracted key condition simulation
                "Indian diet guidelines cardiovascular lifestyle" # The context query
            ]
            
            all_chunks = {}
            for q in queries:
                q_emb = self.embedder.embed(q)
                results = self.faiss_index.search(q_emb, top_k=3)
                for r in results:
                    chunk_id = r['id']
                    if chunk_id not in all_chunks or r['score'] > all_chunks[chunk_id]['score']:
                        all_chunks[chunk_id] = r
            
            # Sort and take top 6
            final_list = list(all_chunks.values())
            final_list.sort(key=lambda x: x['score'], reverse=True)
            return final_list[:6]
        except Exception as e:
            logger.error(f"Failed to retrieve evidence for panel: {e}", exc_info=True)
            return []

    async def run_panel(self, request: PanelRequest, rag_context: list) -> dict:
        try:
            prompt = build_panel_prompt(request, rag_context)
            
            # Use asyncio.wait_for to enforce timeout if needed (though httpx/gemini config might have timeouts)
            # The spec says "PANEL_TIMEOUT_SECONDS"
            timeout = getattr(settings, 'PANEL_TIMEOUT_SECONDS', 12)
            
            task = asyncio.create_task(self.model.generate_content_async(prompt))
            
            response = await asyncio.wait_for(task, timeout=timeout)
            
            raw_text = response.text
            return self.parse_panel_output(raw_text)
            
        except asyncio.TimeoutError:
            logger.error(f"Panel generation timed out after {timeout} seconds.")
            return get_fallback_panel()
        except Exception as e:
            logger.error(f"Failed to run Gemini panel: {e}", exc_info=True)
            return get_fallback_panel()

    def parse_panel_output(self, raw: str) -> dict:
        try:
            # Strip markdown fences just in case Gemini ignored response_mime_type (can happen)
            text = raw.strip()
            if text.startswith("```json"):
                text = text[len("```json"):].strip()
            if text.endswith("```"):
                text = text[:-3].strip()
                
            data = json.loads(text)
            
            if "messages" not in data or len(data["messages"]) < 4:
                raise ValueError("Parsed JSON missing required 'messages' structure")
                
            return data
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to decode JSON from panel output: {e}")
            return get_fallback_panel()
        except Exception as e:
            logger.error(f"Failed to parse panel output: {e}", exc_info=True)
            return get_fallback_panel()
