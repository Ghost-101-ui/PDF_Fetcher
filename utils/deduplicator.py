import pandas as pd
from difflib import SequenceMatcher

def similar(a, b):
    return SequenceMatcher(None, a, b).ratio()

def deduplicate_papers(papers):
    """
    Deduplicate papers based on DOI and Title similarity.
    
    Args:
        papers (list): List of paper dictionaries.
        
    Returns:
        list: Deduplicated list of paper dictionaries.
    """
    if not papers:
        return []
        
    # Convert to standard format list of dicts if not already (it is)
    # Key strategy:
    # 1. Dedupe by DOI (if present)
    # 2. Dedupe by Title (fuzzy match)
    
    # We will use a more manual approach since we want to clear prioritization
    # (maybe prioritize Semantic Scholar or arXiv over CORE if duplicate? Or just keep first found)
    
    unique_papers = []
    seen_dois = set()
    seen_titles = [] # List of (title, index_in_unique)
    
    for paper in papers:
        # Check DOI
        doi = paper.get('doi')
        if doi:
            doi = doi.lower().strip()
            if doi in seen_dois:
                continue
            seen_dois.add(doi)
            
        # Check Title Similarity
        title = paper.get('title', '').lower().strip()
        is_duplicate = False
        for seen_title, idx in seen_titles:
            # Exact match or high similarity
            if title == seen_title or similar(title, seen_title) > 0.9:
                is_duplicate = True
                break
        
        if is_duplicate:
            continue
            
        # Add to unique
        unique_papers.append(paper)
        seen_titles.append((title, len(unique_papers)-1))
        
    return unique_papers
