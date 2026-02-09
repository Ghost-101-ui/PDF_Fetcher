import logging
from scholarly import scholarly

def search_google_scholar(query, limit=10):
    """
    Search Google Scholar for articles using the `scholarly` library.
    
    Args:
        query (str): The search query.
        limit (int): Max results.
        
    Returns:
        list: A list of dictionaries containing paper metadata.
    """
    results = []
    try:
        search_query = scholarly.search_pubs(query)
        
        for _ in range(limit):
            try:
                item = next(search_query)
                bib = item.get('bib', {})
                
                paper = {
                    'title': bib.get('title', 'No Title'),
                    'authors': bib.get('author', []), # scholarly returns a list of strings usually
                    'year': bib.get('pub_year'),
                    'source': 'Google Scholar',
                    'pdf_url': item.get('eprint_url') if item.get('eprint_url') else None,
                    'external_id': item.get('pub_url'),
                    'abstract': bib.get('abstract', '')
                }
                
                # Normalize authors if they are mixed types
                # scholarly might return list of names or sometimes incomplete data
                
                # Try to get better PDF link if available
                if not paper['pdf_url'] and 'pub_url' in item:
                     # sometimes pub_url is the pdf if it ends in pdf
                     if str(item['pub_url']).endswith('.pdf'):
                         paper['pdf_url'] = item['pub_url']

                results.append(paper)
            except StopIteration:
                break
            except Exception as e:
                logging.error(f"Error parsing Google Scholar item: {e}")
                continue
                
    except Exception as e:
        logging.error(f"Error querying Google Scholar: {e}")
        
    return results
