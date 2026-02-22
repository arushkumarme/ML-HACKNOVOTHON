# Medical Report Intelligence System - ML Service

## Overview
This is a production-ready AI-powered Medical Report Intelligence service. It acts as a clinical reasoning engine, providing comprehensive analyses of medical reports and lab values using RAG (Retrieval-Augmented Generation) combined with the Gemini API.

Key capabilities:
1. Retrieval of evidence from a local knowledge base and PubMed.
2. Generating plain-language explanations grounded in evidence.
3. Confidence scoring and hallucination guards.
4. Risk assessment for critical lab values.
5. Template-based action plan generation.
6. A "Second Opinion Panel" simulating a multi-disciplinary team medical debate.

## Setup

1. **Install dependencies:**
   ```bash
   cd ml_service
   pip install -r requirements.txt
   ```

2. **Configure environment:**
   ```bash
   cp .env.example .env
   ```
   Fill in `GEMINI_API_KEY` and optionally `PUBMED_API_KEY`.

3. **Run the service:**
   ```bash
   python main.py
   ```
   The service will start on port 8001 (by default).

## Endpoints

| Method | Path | Description |
|:---|:---|:---|
| GET | `/health` | Health check endpoint returning model variants and stats. |
| POST | `/predict` | Analyze lab values and reports to generate an evidence-backed explanation, risk level, confidence score, and action plan. |
| POST | `/api/panel` | Generate a simulated multi-disciplinary team debate (Second Opinion Panel). |
| GET | `/api/panel/{panel_id}` | Retrieve a previously generated panel by its ID. |

## Environment Variables

| Variable | Required | Default | Description |
|:---|:---:|:---|:---|
| `GEMINI_API_KEY` | **Yes** | - | Google Gemini API key. |
| `PUBMED_API_KEY` | No | - | NIH PubMed API key for higher rate limits. |
| `PUBMED_BASE_URL` | No | `https://eutils.ncbi.nlm.nih.gov/...` | Base URL for E-utilities API. |
| `ML_SERVICE_HOST` | No | `0.0.0.0` | Host IP address to bind to. |
| `ML_SERVICE_PORT` | No | `8001` | Port to bind to. |
| `CONFIDENCE_THRESHOLD` | No | `70` | Threshold below which doctor review is recommended. |
| `DOCTOR_REVIEW_THRESHOLD` | No | `70` | Threshold below which doctor review is explicitly flagged. |
| `EMBEDDING_MODEL` | No | `all-MiniLM-L6-v2` | SentenceTransformer model for embeddings. |
| `GEMINI_MODEL` | No | `gemini-1.5-flash` | Gemini model name. |
| `GEMINI_TEMPERATURE` | No | `0.3` | Default temperature for Gemini generation. |
| `GEMINI_MAX_TOKENS` | No | `2500` | Max tokens for Gemini response. |
| `PANEL_FALLBACK_ENABLED` | No | `true` | Enable predefined fallback panel on error/timeout. |
| `PANEL_TIMEOUT_SECONDS` | No | `12` | Timeout for panel generation. |

## How RAG Works
The service embeds patient lab values and medical context using a SentenceTransformer. It then searches a local FAISS index populated from curated knowledge chunks (`data/knowledge_base.json`). Additionally, it queries PubMed's `esearch` and `efetch` APIs in real-time to augment the context with recent evidence. This context is then formatted and sent to the LLM to ground its findings.

## How Confidence Scoring Works
Confidence (0-100) is deterministically calculated without extra LLM calls. It evaluates:
1. **Evidence Coverage (30%):** Points based on the number of retrieved strong-evidence chunks.
2. **Source Authority (25%):** Checking if matched sources are highly reputable (e.g., WHO, ICMR).
3. **Lab Value Coverage (25%):** Percentage of submitted lab values explicitly mentioned in the generated explanation.
4. **Semantic Consistency (20%):** Checking for appropriate "hedging" language instead of diagnostic certainty.

If the score is below the threshold, the system flags the report as needing doctor review.

## Fallback Behavior
The ML service operates on a **Trust > Intelligence** philosophy. 
If Gemini generation fails, parse errors occur, or validation rules flag dangerous diagnostic language:
- For the `predict` endpoint: It generates a safe generic message urging a doctor consultation.
- For the `panel` endpoint: It returns a demo-safe pre-built simulated panel discussion to ensure uptime.

## Running Tests
Run tests using pytest:
```bash
pytest tests/
```
