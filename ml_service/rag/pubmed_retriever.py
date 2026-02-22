from Bio import Entrez
import httpx
import xml.etree.ElementTree as ET
from typing import List, Dict
from core.config import settings
from core.logger import get_logger

logger = get_logger(__name__)

class PubMedRetriever:
    def __init__(self):
        Entrez.email = "ml_service@example.com" # Required by Entrez
        if settings.PUBMED_API_KEY:
            Entrez.api_key = settings.PUBMED_API_KEY
            
    async def fetch_abstracts(self, disease_name: str, max_results: int = 3) -> List[Dict]:
        try:
            logger.info(f"Searching PubMed for condition: {disease_name}")
            
            # Step 1: Search for IDs using httpx for async
            search_url = f"{settings.PUBMED_BASE_URL}esearch.fcgi"
            params = {
                "db": "pubmed",
                "term": disease_name,
                "retmax": max_results,
                "retmode": "json",
                "sort": "relevance"
            }
            if settings.PUBMED_API_KEY:
                params["api_key"] = settings.PUBMED_API_KEY

            async with httpx.AsyncClient(timeout=10.0) as client:
                search_resp = await client.get(search_url, params=params)
                search_resp.raise_for_status()
                search_data = search_resp.json()
                
            id_list = search_data.get("esearchresult", {}).get("idlist", [])
            if not id_list:
                logger.info(f"No PubMed results found for {disease_name}")
                return []

            # Step 2: Fetch summaries / abstracts
            fetch_url = f"{settings.PUBMED_BASE_URL}efetch.fcgi"
            fetch_params = {
                "db": "pubmed",
                "id": ",".join(id_list),
                "retmode": "xml"
            }
            if settings.PUBMED_API_KEY:
                fetch_params["api_key"] = settings.PUBMED_API_KEY

            async with httpx.AsyncClient(timeout=10.0) as client:
                fetch_resp = await client.get(fetch_url, params=fetch_params)
                fetch_resp.raise_for_status()
                
            # Parse XML
            root = ET.fromstring(fetch_resp.content)
            results = []
            
            for article in root.findall(".//PubmedArticle"):
                try:
                    pmid = article.find(".//PMID").text
                    title = article.find(".//ArticleTitle").text or "No title"
                    
                    abstract_texts = article.findall(".//AbstractText")
                    abstract = " ".join([t.text for t in abstract_texts if t.text])
                    if not abstract:
                        continue # Skip articles without abstracts
                        
                    authors_list = article.findall(".//Author")
                    authors = []
                    for author in authors_list:
                        last_name = author.find("LastName")
                        initials = author.find("Initials")
                        if last_name is not None and initials is not None:
                            authors.append(f"{last_name.text} {initials.text}")
                            
                    # Extract pubdate roughly
                    pub_date_node = article.find(".//PubDate")
                    pub_year = pub_date_node.find("Year") if pub_date_node is not None else None
                    pub_date = pub_year.text if pub_year is not None else "Unknown"

                    results.append({
                        "pmid": pmid,
                        "title": title,
                        "abstract": abstract,
                        "authors": authors,
                        "pub_date": pub_date,
                        "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
                    })
                except Exception as e:
                    logger.warning(f"Failed to parse a PubMed article: {e}")
                    continue
                    
            logger.info(f"Successfully fetched {len(results)} abstracts from PubMed")
            return results

        except Exception as e:
            logger.error(f"PubMed fetch failed for {disease_name}: {e}", exc_info=True)
            return []
