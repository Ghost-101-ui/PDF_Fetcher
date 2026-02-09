import re

def clean_filename(text):
    """
    Sanitize text for use as a filename.
    
    Args:
        text (str): The text to sanitize.
        
    Returns:
        str: The sanitized filename string.
    """
    # Remove invalid characters for Windows filenames
    # < > : " / \ | ? *
    text = re.sub(r'[<>:"/\\|?*]', '', text)
    # Remove control characters
    text = re.sub(r'[\x00-\x1f]', '', text)
    # Collapse whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def generate_filename(paper):
    """
    Generate a standardized filename for a paper.
    Format: Author_Year_ShortTitle.pdf
    """
    authors = paper.get('authors', [])
    first_author = authors[0] if authors else "Unknown"
    # Take only last name of first author if possible
    last_name = first_author.split()[-1] if first_author else "Unknown"
    
    year = paper.get('year') or "NoYear"
    
    title = paper.get('title', 'NoTitle')
    # Shorten title to first 5 words or 50 chars
    short_title = " ".join(title.split()[:6])
    if len(short_title) > 50:
        short_title = short_title[:50]
        
    raw_name = f"{last_name}_{year}_{short_title}"
    cleaned_name = clean_filename(raw_name)
    
    return f"{cleaned_name}.pdf"
