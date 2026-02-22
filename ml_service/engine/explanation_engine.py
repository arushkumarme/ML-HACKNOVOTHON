import google.generativeai as genai
from core.config import settings
from core.logger import get_logger

logger = get_logger(__name__)

EXPLANATION_SYSTEM_PROMPT = """
You are a medical explainer AI for an evidence-based health platform.

RULES YOU MUST FOLLOW:
1. Answer ONLY from the RAG evidence provided. Do not use outside knowledge.
2. NEVER diagnose. Use language like "may indicate", "could suggest", "is associated with".
3. NEVER prescribe treatment or specific medication.
4. ALWAYS recommend consulting a qualified doctor for medical decisions.
5. If the evidence is insufficient to explain a finding, say: "Insufficient evidence to explain this finding. Please consult your doctor."
6. Use the explanation_level to adjust language:
   - child: extremely simple, no medical terms
   - patient: plain English, explain medical terms in brackets
   - medical_student: include clinical context and pathophysiology
   - doctor: full clinical language, assume medical knowledge
7. Be reassuring but honest. Do not catastrophize. Do not minimize serious findings.
8. Keep response under 400 words.
9. Structure response as: [What we found] → [What this may mean] → [Why this matters].

DISCLAIMER: Always end with: "This explanation is for educational purposes only and does not constitute medical advice."
"""

class ExplanationEngine:
    def __init__(self):
        genai.configure(api_key=settings.GEMINI_API_KEY)
        self.model = genai.GenerativeModel(
            model_name=settings.GEMINI_MODEL,
            system_instruction=EXPLANATION_SYSTEM_PROMPT,
            generation_config=genai.GenerationConfig(
                temperature=settings.GEMINI_TEMPERATURE,
                max_output_tokens=settings.GEMINI_MAX_TOKENS,
            )
        )

    async def generate_explanation(self, lab_values: list, rag_context: list[dict], patient_context: dict, explanation_level: str) -> str:
        try:
            # Build context string
            context_str = f"Age: {patient_context.get('age', 'Unknown')}, Gender: {patient_context.get('gender', 'Unknown')}\n"
            context_str += f"Conditions: {', '.join(patient_context.get('known_conditions', []))}\n"
            
            # Build lab values string
            lab_vals_str = "\n".join([f"- {lv.test_name}: {lv.value} {lv.unit} (Flag: {lv.flag})" for lv in lab_values])
            
            # Build RAG evidence string
            evidence_str = "\n\n".join([f"SOURCE: {c.get('source_name', 'Unknown')}\nCONTENT: {c.get('content', '')}" for c in rag_context])
            
            prompt = (
                f"Patient Context: {context_str}\n"
                f"Explanation Level: {explanation_level}\n\n"
                f"Lab Values:\n{lab_vals_str}\n\n"
                f"Evidence:\n{evidence_str}\n\n"
                f"Generate explanation based ONLY on the evidence."
            )

            # Generate response
            response = await self.model.generate_content_async(prompt)
            return response.text.strip()
            
        except Exception as e:
            logger.error(f"Failed to generate explanation with Gemini: {e}", exc_info=True)
            return (
                "An error occurred while generating this explanation. "
                "The findings require direct evaluation by a qualified healthcare professional. "
                "Please consult your doctor with this report. "
                "This explanation is for educational purposes only and does not constitute medical advice."
            )
