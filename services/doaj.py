import requests
import urllib.parse

def search_doaj(query, limit=10):
    """
    Search DOAJ (Directory of Open Access Journals) for articles.
    
    Args:
        query (str): The search query.
        limit (int): Max results.
        
    Returns:
        list: A list of dictionaries containing paper metadata.
    """
    # DOAJ Search API for articles
    # Docs: https://doaj.org/api/v1/docs#search
    # Endpoint: /api/v1/search/articles/{query}
    
    base_url = "https://doaj.org/api/v1/search/articles/"
    
    # URL encode the query
    encoded_query = urllib.parse.quote(query)
    url = f"{base_url}{encoded_query}"
    
    params = {
        "pageSize": limit,
        "page": 1,
        "sort": "year:desc" # sorting by year descending
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            papers = []
            
            for item in data.get('results', []):
                bibjson = item.get('bibjson', {})
                
                paper = {}
                paper['title'] = bibjson.get('title', 'No Title')
                
                # Authors
                authors = [a.get('name') for a in bibjson.get('author', [])]
                paper['authors'] = authors
                
                # Year
                paper['year'] = bibjson.get('year')
                
                # PDF Link
                pdf_url = None
                for link in bibjson.get('link', []):
                    if link.get('type') == 'fulltext':
                         pdf_url = link.get('url')
                         break
                
                # Fallback to journal url if fulltext not explicitly marked but often it is
                
                paper['pdf_url'] = pdf_url
                paper['source'] = 'DOAJ'
                
                # DOI
                identifiers = bibjson.get('identifier', [])
                paper['doi'] = None
                for ident in identifiers:
                    if ident.get('type') == 'doi':
                        paper['doi'] = ident.get('id')
                        break
                
                paper['external_id'] = item.get('id')
                
                if pdf_url:
                    papers.append(paper)
                    
            return papers
        else:
            print(f"DOAJ API Error: {response.status_code}")
            return []
            
    except Exception as e:
        print(f"Error fetching from DOAJ: {e}")
        return []
