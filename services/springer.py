import requests
from bs4 import BeautifulSoup
import logging

def search_springer(query, limit=10):
    """
    Search SpringerLink for articles.
    
    Args:
        query (str): The search query.
        limit (int): Max results.
        
    Returns:
        list: A list of dictionaries containing paper metadata.
    """
    base_url = "https://link.springer.com/search"
    
    params = {
        "query": query,
        "facet-content-type": "Article" # Filter for articles
    }
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
        "Accept-Encoding": "gzip, deflate, br",
        "DNT": "1",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
        "Sec-Fetch-Dest": "document",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-Site": "same-origin",
        "Sec-Fetch-User": "?1",
        "Pragma": "no-cache",
        "Cache-Control": "no-cache"
    }
    
    results = []
    
    try:
        response = requests.get(base_url, params=params, headers=headers, timeout=10)
        if response.status_code != 200:
            logging.error(f"SpringerLink responded with {response.status_code}")
            return []
            
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Select result items
        # The structure of SpringerLink search results changes occasionally.
        # Currently, it's often an `ol` with `li` items having class `app-card-open class` or similar
        # Let's inspect typical structure for `app-card-open` or `c-card-open` blocks. 
        # Actually, simpler is `#results-list > li`
        
        items = soup.select('#results-list > li')
        
        for item in items[:limit]:
            try:
                paper = {}
                
                # Title
                title_elem = item.select_one('h2 a')
                if not title_elem:
                    continue
                paper['title'] = title_elem.get_text(strip=True)
                link = title_elem.get('href')
                if link and not link.startswith('http'):
                    link = f"https://link.springer.com{link}"
                paper['external_id'] = link
                
                # Authors
                auth_elems = item.select('.c-author-list__item') # older structure?
                # or `.c-meta__item--author`
                # Let's try flexible selection
                authors = []
                meta_authors = item.select('span.c-meta__author a') # Example selector
                if not meta_authors:
                     # Try alternative
                     meta_authors = item.select('.c-author-list a')

                if meta_authors:
                    authors = [a.get_text(strip=True) for a in meta_authors]
                
                paper['authors'] = authors
                
                # Year
                # Usually in `.c-meta__item--block-date` or similar
                year_elem = item.select_one('.c-meta__item--block-date') # common
                if not year_elem:
                    year_elem = item.select_one('span[data-test="published-on"]')
                
                if year_elem:
                    year_text = year_elem.get_text(strip=True)
                    # Extract year (last 4 digits typically)
                    # e.g. "20 Oct 2023"
                    try:
                        paper['year'] = int(year_text[-4:])
                    except:
                        paper['year'] = None
                else:
                    paper['year'] = None
                    
                # PDF Link
                # Look for "Download PDF" links
                pdf_elem = item.select_one('a.c-pdf-link')
                if pdf_elem:
                    pdf_href = pdf_elem.get('href')
                    if pdf_href and not pdf_href.startswith('http'):
                         paper['pdf_url'] = f"https://link.springer.com{pdf_href}"
                    else:
                        paper['pdf_url'] = pdf_href
                else:
                    paper['pdf_url'] = None
                
                paper['source'] = 'SpringerLink'
                results.append(paper)
                
            except Exception as item_err:
                logging.error(f"Error parsing Springer item: {item_err}")
                continue
                
    except Exception as e:
        logging.error(f"Error searching SpringerLink: {e}")
        
    return results
