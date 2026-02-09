import requests
import os

def search_core(query, limit=10):
    """
    Search CORE API (v3) for papers.
    Requires CORE_API_KEY environment variable or argument.
    
    Args:
        query (str): The search query.
        limit (int): Max results.
        
    Returns:
        list: A list of dictionaries containing paper metadata.
    """
    api_key = os.environ.get("CORE_API_KEY")
    if not api_key:
        # Fallback or warning
        # Since the user didn't provide one, we might return empty or mock if this was a test, 
        # but for production code we return empty with a log.
        print("CORE API Key not found. Set CORE_API_KEY environment variable.")
        return []

    base_url = "https://api.core.ac.uk/v3/search/works"
    
    try:
        # CORE search syntax is specific. simpler query for now.
        payload = {
            "q": query,
            "limit": limit
        }
        
        headers = {"Authorization": f"Bearer {api_key}"}
        
        response = requests.post(base_url, json=payload, headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            papers = []
            
            for item in data.get('results', []):
                paper = {}
                paper['title'] = item.get('title', 'No Title')
                
                # Authors
                authors = [a.get('name') for a in item.get('authors', [])]
                paper['authors'] = authors
                
                paper['year'] = item.get('yearPublished')
                
                # PDF Link
                # CORE v3 structure for download url
                pdf_url = item.get('downloadUrl')
                
                paper['pdf_url'] = pdf_url
                paper['source'] = 'CORE'
                paper['doi'] = item.get('doi')
                paper['external_id'] = str(item.get('id'))
                
                if pdf_url:
                    papers.append(paper)
                    
            return papers
        else:
            print(f"CORE API Error: {response.status_code} - {response.text}")
            return []
            
    except Exception as e:
        print(f"Error fetching from CORE: {e}")
        return []
