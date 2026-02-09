import asyncio
from services.arxiv import search_arxiv
from services.semantic_scholar import search_semantic_scholar
from services.core import search_core
from services.doaj import search_doaj
from utils.deduplicator import deduplicate_papers

def test_services():
    print("Testing arXiv (Relevance)...")
    arxiv_res = search_arxiv("generative ai", limit=5)
    print(f"arXiv found {len(arxiv_res)} papers")
    if arxiv_res:
        print(f"Sample: {arxiv_res[0]['title']}")
    
    print("\nTesting Semantic Scholar...")
    ss_res = search_semantic_scholar("generative ai", limit=5)
    print(f"Semantic Scholar found {len(ss_res)} papers")
    if ss_res:
        print(f"Sample: {ss_res[0]['title']}")
        
    print("\nTesting DOAJ...")
    do_res = search_doaj("generative ai", limit=5)
    print(f"DOAJ found {len(do_res)} papers")
    if do_res:
        print(f"Sample: {do_res[0]['title']}")

    print("\nTesting CORE (might fail without key)...")
    core_res = search_core("generative ai", limit=5)
    print(f"CORE found {len(core_res)} papers")
    
    all_papers = arxiv_res + ss_res + core_res + do_res
    print(f"\nTotal papers: {len(all_papers)}")
    
    deduped = deduplicate_papers(all_papers)
    print(f"After deduplication: {len(deduped)}")
    
if __name__ == "__main__":
    test_services()
