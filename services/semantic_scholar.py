import requests
import time

def search_semantic_scholar(query, limit=10):
    """
    Search Semantic Scholar for papers.
    
    Args:
        query (str): The search query.
        limit (int): Max results.
        
    Returns:
        list: A list of dictionaries containing paper metadata.
    """
    base_url = "https://api.semanticscholar.org/graph/v1/paper/search"
    
    # Fields to retrieve
    fields = "title,authors,year,openAccessPdf,externalIds,url"
    
    params = {
        "query": query,
        "limit": limit,
        "fields": fields
    }
    
    try:
        response = requests.get(base_url, params=params)
        
        if response.status_code == 200:
            data = response.json()
            papers = []
            
            for item in data.get('data', []):
                paper = {}
                paper['title'] = item.get('title', 'No Title')
                
                # Authors
                authors = [a.get('name') for a in item.get('authors', [])]
                paper['authors'] = authors
                
                paper['year'] = item.get('year')
                
                # PDF Link - check openAccessPdf
                pdf_info = item.get('openAccessPdf')
                pdf_url = pdf_info.get('url') if pdf_info else None
                
                paper['pdf_url'] = pdf_url
                paper['source'] = 'Semantic Scholar'
                
                # DOI
                external_ids = item.get('externalIds', {})
                paper['doi'] = external_ids.get('DOI')
                paper['external_id'] = item.get('paperId')
                
                # Requirement: Keep only papers with direct PDF links
                if pdf_url:
                    papers.append(paper)
            
            return papers
        elif response.status_code == 429:
            print("Semantic Scholar Rate Limit Exceeded.")
            return []
        else:
            print(f"Semantic Scholar API Error: {response.status_code}")
            return []
            
    except Exception as e:
        print(f"Error fetching from Semantic Scholar: {e}")
        return []
