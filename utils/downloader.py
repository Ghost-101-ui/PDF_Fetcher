import aiohttp
import asyncio
import os
from pathlib import Path
from utils.filename_cleaner import generate_filename

async def download_file(session, url, save_path, progress_callback=None):
    try:
        async with session.get(url, timeout=30) as response:
            if response.status == 200:
                with open(save_path, 'wb') as f:
                    while True:
                        chunk = await response.content.read(1024)
                        if not chunk:
                            break
                        f.write(chunk)
                if progress_callback:
                    progress_callback()
                return True
            else:
                return False
    except Exception as e:
        print(f"Failed to download {url}: {e}")
        return False

async def download_papers(papers, save_dir, progress_bar=None):
    """
    Download papers asynchronously.
    
    Args:
        papers (list): List of papers to download.
        save_dir (str): Directory to save files.
        progress_bar (streamlit.progress): Optional Streamlit progress bar.
    """
    save_path = Path(save_dir)
    save_path.mkdir(parents=True, exist_ok=True)
    
    async with aiohttp.ClientSession() as session:
        tasks = []
        total = len(papers)
        completed = 0
        
        def update_progress():
            nonlocal completed
            completed += 1
            if progress_bar:
                progress_bar.progress(completed / total, text=f"Downloaded {completed}/{total} papers")

        for paper in papers:
            url = paper.get('pdf_url')
            if not url:
                update_progress() # Count as done (skipped)
                continue
                
            filename = generate_filename(paper)
            file_path = save_path / filename
            
            task = asyncio.create_task(download_file(session, url, file_path, update_progress))
            tasks.append(task)
            
        results = await asyncio.gather(*tasks)
        
    return results
