import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime

def search_arxiv(query, limit=10):
    """
    Search arXiv for papers.
    
    Args:
        query (str): The search query.
        limit (int): Max results.
        
    Returns:
        list: A list of dictionaries containing paper metadata.
    """
    base_url = 'http://export.arxiv.org/api/query?'
    
    # Improved query logic
    # If the user provides boolean operators or prefixes, trust them.
    # Otherwise, search in title OR abstract for better relevance than "all:"
    
    if ':' in query or ' AND ' in query or ' OR ' in query:
        search_query = query
    else:
        # Default to Title or Abstract search for keywords
        # arXiv format: ti:query OR abs:query
        # We need to be careful with spaces. Groups: (ti:A AND ti:B) OR (abs:A AND abs:B)?
        # Simpler: all:query is broad. ti:query is successful.
        # Let's stick to `all:` but sort by relevance if keyword is simple?
        # User asked for "more accurate".
        # Let's try `all:{query}` but maybe `sortBy=relevance` instead of `submittedDate`?
        search_query = f'all:{query}'

    params = {
        'search_query': search_query,
        'start': 0,
        'max_results': limit,
        'sortBy': 'relevance', # Changed from submittedDate to relevance for accuracy
        'sortOrder': 'descending'
    }
    
    url = base_url + urllib.parse.urlencode(params)
    
    try:
        response = urllib.request.urlopen(url)
        data = response.read().decode('utf-8')
        root = ET.fromstring(data)
        
        # arXiv atom namespace
        ns = {'atom': 'http://www.w3.org/2005/Atom', 'arxiv': 'http://arxiv.org/schemas/atom'}
        
        papers = []
        
        for entry in root.findall('atom:entry', ns):
            paper = {}
            
            # Title
            title = entry.find('atom:title', ns).text
            paper['title'] = title.replace('\n', ' ').strip() if title else "No Title"
            
            # Authors
            authors = []
            for author in entry.findall('atom:author', ns):
                name = author.find('atom:name', ns).text
                if name:
                    authors.append(name)
            paper['authors'] = authors
            
            # Year (Published)
            published = entry.find('atom:published', ns).text
            if published:
                try:
                    dt = datetime.strptime(published, '%Y-%m-%dT%H:%M:%SZ')
                    paper['year'] = dt.year
                except ValueError:
                    paper['year'] = None
            else:
                paper['year'] = None
                
            # PDF Link
            pdf_link = None
            for link in entry.findall('atom:link', ns):
                if link.attrib.get('title') == 'pdf':
                    pdf_link = link.attrib.get('href')
                    break
            
            paper['pdf_url'] = pdf_link
            paper['source'] = 'arXiv'
            paper['doi'] = None # arXiv usually doesn't provide DOI in this feed efficiently, but sometimes does.
            
            # Check for DOI link
            for link in entry.findall('atom:link', ns):
                if link.attrib.get('rel') == 'related' and 'doi.org' in link.attrib.get('href', ''):
                    # extract doi? maybe too complex for now, keep it simple
                    pass

            # ID (unique)
            paper['external_id'] = entry.find('atom:id', ns).text
            
            # Only add if we have a PDF link (per requirements "Keep only papers with direct PDF links" - though requirements said "Display results... Keep only papers with direct PDF links")
            # If arXiv entry doesn't have a PDF link, we might skip it or just have None.
            # Requirement 3 says "Keep only papers with direct PDF links".
            if pdf_link:
                papers.append(paper)
                
        return papers

    except Exception as e:
        print(f"Error fetching from arXiv: {e}")
        return []
