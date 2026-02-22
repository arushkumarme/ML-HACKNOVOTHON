import pytest
from unittest.mock import patch, MagicMock
from rag.knowledge_base import KnowledgeBase
from rag.faiss_index import FaissIndex
from rag.pubmed_retriever import PubMedRetriever
from rag.retriever import Retriever

def test_knowledge_base_load():
    kb = KnowledgeBase()
    assert isinstance(kb.get_all_chunks(), list)

def test_faiss_index():
    fi = FaissIndex.get_instance()
    chunks = [{"id": "t1", "content": "Diabetes is high glucose."}]
    fi.build_index(chunks)
    assert fi.index is not None
    
    # search
    from rag.embedder import Embedder
    emb = Embedder.get_instance()
    q = emb.embed("glucose")
    results = fi.search(q, 1)
    assert len(results) == 1
    assert results[0]['id'] == 't1'

@pytest.mark.asyncio
async def test_pubmed_retriever():
    pr = PubMedRetriever()
    with patch('httpx.AsyncClient.get') as mock_get:
        # Mock successful response
        mock_resp1 = MagicMock()
        mock_resp1.json.return_value = {"esearchresult": {"idlist": ["12345"]}}
        mock_resp1.raise_for_status.return_value = None
        
        mock_resp2 = MagicMock()
        mock_resp2.content = b'<PubmedArticleSet><PubmedArticle><MedlineCitation><PMID>12345</PMID><Article><ArticleTitle>Test</ArticleTitle><Abstract><AbstractText>Test abstract</AbstractText></Abstract></Article></MedlineCitation></PubmedArticle></PubmedArticleSet>'
        mock_resp2.raise_for_status.return_value = None
        
        mock_get.side_effect = [mock_resp1, mock_resp2]
        
        res = await pr.fetch_abstracts("diabetes")
        assert len(res) == 1
        assert res[0]['pmid'] == "12345"
