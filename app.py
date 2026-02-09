import streamlit as st
import pandas as pd
import asyncio
import os
from datetime import datetime

# Import Services
from services.semantic_scholar import search_semantic_scholar
from services.arxiv import search_arxiv
from services.core import search_core
from services.doaj import search_doaj
from services.google_scholar import search_google_scholar
from services.springer import search_springer
from services.ieee import search_ieee

# Import Utils
from utils.deduplicator import deduplicate_papers
from utils.downloader import download_papers
from utils.filename_cleaner import clean_filename

st.set_page_config(page_title="OpenScholar Fetcher", layout="wide")

def main():
    st.title("🎓 OpenScholar Fetcher")
    st.markdown("Fetch, filter, and download open-access research papers from **arXiv**, **Semantic Scholar**, **CORE**, **DOAJ**, **Google Scholar**, **SpringerLink**, and **IEEE Xplore**.")
    
    # Sidebar Filters
    st.sidebar.header("Search Settings")
    
    # Max Results Slider
    max_results = st.sidebar.slider("Max Results (per source)", 10, 100, 20)
    
    current_year = datetime.now().year
    year_range = st.sidebar.slider("Year Range", 1990, current_year, (2015, current_year))
    
    st.sidebar.subheader("Sources")
    use_semantic = st.sidebar.checkbox("Semantic Scholar", True)
    use_arxiv = st.sidebar.checkbox("arXiv", True)
    use_core = st.sidebar.checkbox("CORE", True)
    use_doaj = st.sidebar.checkbox("DOAJ", True)
    use_google = st.sidebar.checkbox("Google Scholar", False)
    use_springer = st.sidebar.checkbox("SpringerLink", False)
    use_ieee = st.sidebar.checkbox("IEEE Xplore", False)
    
    # Main Search
    query = st.text_input("Enter keywords (e.g., \"deep learning\" AND transformer)", "deep learning")
    
    # Windows Asyncio Policy
    if os.name == 'nt':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

    if st.button("Search Papers"):
        if not query:
            st.warning("Please enter a keyword.")
            return
            
        st.session_state['search_query'] = query # process executed query
        st.info(f"Searching for '{query}' with limit {max_results} per source...")
        
        results = []
        status_text = st.empty()
        
        # Sequential Fetching with Status Updates
        
        if use_semantic:
            status_text.text("Querying Semantic Scholar...")
            ss_results = search_semantic_scholar(query, limit=max_results)
            st.toast(f"Semantic Scholar: Found {len(ss_results)}")
            results.extend(ss_results)
            
        if use_arxiv:
            status_text.text("Querying arXiv...")
            ax_results = search_arxiv(query, limit=max_results)
            st.toast(f"arXiv: Found {len(ax_results)}")
            results.extend(ax_results)
            
        if use_core:
            status_text.text("Querying CORE...")
            co_results = search_core(query, limit=max_results)
            if co_results:
                st.toast(f"CORE: Found {len(co_results)}")
            results.extend(co_results)

        if use_doaj:
            status_text.text("Querying DOAJ...")
            do_results = search_doaj(query, limit=max_results)
            st.toast(f"DOAJ: Found {len(do_results)}")
            results.extend(do_results)

        if use_google:
            status_text.text("Querying Google Scholar...")
            gs_results = search_google_scholar(query, limit=max_results)
            st.toast(f"Google Scholar: Found {len(gs_results)}")
            results.extend(gs_results)

        if use_springer:
            status_text.text("Querying SpringerLink...")
            sp_results = search_springer(query, limit=max_results)
            st.toast(f"SpringerLink: Found {len(sp_results)}")
            results.extend(sp_results)

        if use_ieee:
            status_text.text("Querying IEEE Xplore...")
            ie_results = search_ieee(query, limit=max_results)
            st.toast(f"IEEE Xplore: Found {len(ie_results)}")
            results.extend(ie_results)
            
        status_text.text("Processing & Deduplicating results...")
        
        # Filter by Year
        filtered_results = []
        start_year, end_year = year_range
        for p in results:
            y = p.get('year')
            if y:
                try:
                    y_int = int(y)
                    if start_year <= y_int <= end_year:
                        filtered_results.append(p)
                except:
                    # Keep if strict year filtering is not critical or log?
                    # Let's be strict as per user range.
                    pass
            else:
                # Decide policy on no-year papers.
                # Currently excluding them to allow strict filtering.
                pass
                
        # Deduplicate
        deduped_results = deduplicate_papers(filtered_results)
        
        st.session_state['results'] = deduped_results
        status_text.success(f"Found {len(deduped_results)} unique papers.")

    # Display Results
    if 'results' in st.session_state and st.session_state['results']:
        papers = st.session_state['results']
        
        if not papers:
            st.warning("No papers found matching the criteria.")
        else:
            df_data = []
            for i, p in enumerate(papers):
                df_data.append({
                    "Select": True,
                    "Title": p['title'],
                    "Authors": ", ".join(p['authors']) if p['authors'] else "Unknown",
                    "Year": p['year'],
                    "Source": p['source'],
                    "PDF Link": p['pdf_url']
                })
                
            df = pd.DataFrame(df_data)
            
            st.subheader("Search Results")
            
            # Display editable dataframe
            edited_df = st.data_editor(
                df,
                column_config={
                    "PDF Link": st.column_config.LinkColumn("PDF Link"),
                },
                hide_index=True,
                use_container_width=True
            )
            
            # Download Logic
            if st.button("Download Selected Papers"):
                selected_indices = edited_df[edited_df["Select"]].index.tolist()
                
                if not selected_indices:
                    st.warning("No papers selected.")
                else:
                    selected_papers = [papers[i] for i in selected_indices]
                    
                    # Create download folder
                    current_query = st.session_state.get('search_query', 'papers')
                    folder_name = clean_filename(current_query)
                    save_dir = os.path.join(os.getcwd(), "downloads", folder_name)
                    
                    st.write(f"Downloading {len(selected_papers)} papers to: `{save_dir}`")
                    
                    progress_bar = st.progress(0, text="Starting download...")
                    
                    # Run async download
                    asyncio.run(download_papers(selected_papers, save_dir, progress_bar))
                    
                    st.success(f"Download complete! Saved to {save_dir}")

if __name__ == "__main__":
    main()
