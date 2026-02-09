import requests
import logging
from bs4 import BeautifulSoup
import json

def search_ieee(query, limit=10):
    """
    Search IEEE Xplore for articles.
    WARNING: IEEE Xplore is heavily dynamic and API-gated. This is a best-effort scraper 
    that attempts to hit their metadata search endpoint if possible, or warns if not feasible.
    
    Actually, IEEE Xplore's main search is via POST to `/rest/search`.
    We can try to mimic that.
    """
    base_url = "https://ieeexplore.ieee.org/rest/search"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
        "Content-Type": "application/json",
        "Origin": "https://ieeexplore.ieee.org",
        "Referer": "https://ieeexplore.ieee.org/search/searchresult.jsp"
    }
    
    payload = {
        "newsearch": True,
        "queryText": query,
        "maxRecords": limit,
        "summaryText": True # sometimes needed
    }
    
    results = []
    
    try:
        response = requests.post(base_url, json=payload, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            records = data.get('records', [])
            
            for record in records:
                paper = {}
                paper['title'] = record.get('articleTitle', 'No Title')
                
                # Authors
                authors = []
                for a in record.get('authors', []):
                    authors.append(a.get('preferredName', 'Unknown'))
                paper['authors'] = authors
                
                # Year
                paper['year'] = record.get('publicationYear')
                
                # DOI
                paper['doi'] = record.get('doi')
                
                # PDF Link
                # IEEE Xplore PDFs are usually protected/require storage of cookies or auth
                # But we can construct the link: https://ieeexplore.ieee.org/stamp/stamp.jsp?tp=&arnumber={arnumber}
                arnumber = record.get('articleNumber')
                if arnumber:
                    paper['pdf_url'] = f"https://ieeexplore.ieee.org/stamp/stamp.jsp?tp=&arnumber={arnumber}"
                    paper['external_id'] = f"https://ieeexplore.ieee.org/document/{arnumber}"
                else:
                    paper['pdf_url'] = None
                    paper['external_id'] = None
                
                paper['source'] = 'IEEE Xplore'
                results.append(paper)
        else:
            logging.error(f"IEEE Xplore API returned: {response.status_code}")
            
    except Exception as e:
        logging.error(f"Error searching IEEE Xplore: {e}")
        
    return results
