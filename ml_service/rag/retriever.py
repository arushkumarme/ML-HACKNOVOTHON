from typing import List, Dict
from rag.embedder import Embedder
from rag.faiss_index import FaissIndex
from rag.pubmed_retriever import PubMedRetriever
from core.logger import get_logger

logger = get_logger(__name__)

class Retriever:
    def __init__(self):
        self.embedder = Embedder.get_instance()
        self.faiss_index = FaissIndex.get_instance()
        self.pubmed = PubMedRetriever()

    async def retrieve(self, lab_values: List[Dict], report_text: str, condition_tags: List[str]) -> List[Dict]:
        try:
            logger.info("Starting hybrid retrieval process")
            all_results = {}
            
            # 1. Build multiple query strings
            queries = []
            
            # Query from explicit conditions
            if condition_tags:
                queries.append(" Medical guidelines and evidence for " + " ".join(condition_tags))
                
            # Query from abnormal lab values
            abnormal_labs = [lv for lv in lab_values if lv.get('flag') and lv['flag'] not in ['NORMAL']]
            if abnormal_labs:
                lab_str = " ".join([f"{lv['test_name']} {lv['flag']}" for lv in abnormal_labs])
                queries.append(f"Clinical significance of abnormal lab values: {lab_str}")
                
            # Fallback query if others are empty
            if not queries:
                queries.append("General health assessment and routine blood work interpretation.")
                
            # Add general report context piece if available
            if report_text:
                queries.append(f"Medical report findings: {report_text[:500]}")

            # 2. Search FAISS index with each query
            for query in queries:
                query_embedding = self.embedder.embed(query)
                # 3. Search local index
                local_results = self.faiss_index.search(query_embedding, top_k=3)
                
                # 4. Deduplicate local results
                for res in local_results:
                    chunk_id = res['id']
                    if chunk_id not in all_results or res['score'] > all_results[chunk_id]['score']:
                        res['source_type'] = 'local'
                        all_results[chunk_id] = res

            final_results = list(all_results.values())
            
            # 5. Fetch PubMed abstracts for top conditions (max 2)
            pubmed_results = []
            for tag in condition_tags[:2]:
                query_term = tag.replace('_', ' ')
                abstracts = await self.pubmed.fetch_abstracts(query_term, max_results=2)
                for abs_data in abstracts:
                    pubmed_results.append({
                        "id": f"pubmed_{abs_data['pmid']}",
                        "source_name": f"PubMed: {abs_data['title']} ({abs_data['pub_date']})",
                        "source_url": abs_data['url'],
                        "content": abs_data['abstract'],
                        "evidence_strength": "Observational", # Default for pubmed search
                        "score": 0.8, # Static high score to prioritize pubmed
                        "source_type": "pubmed"
                    })
                    
            # 6. Merge local chunks + PubMed results into unified list
            final_results.extend(pubmed_results)
            
            # 7. Score and rank by relevance (already have scores, just sort)
            final_results.sort(key=lambda x: x['score'], reverse=True)
            
            # 8. Return top 8 chunks maximum
            top_results = final_results[:8]
            logger.info(f"Retrieved {len(top_results)} valid evidence chunks.")
            
            return top_results
            
        except Exception as e:
            logger.error(f"Retrieval orchestrator failed: {e}", exc_info=True)
            return []
