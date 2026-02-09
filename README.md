# OpenScholar Fetcher

A keyword-based academic research paper collection tool that automatically finds open-access research papers, journals, and surveys, displays them in a selectable UI, and bulk-downloads selected PDFs into a single folder.

## Features

- **Keyword Search**: Supports AND/OR and exact match quotes.
- **Multi-Source Fetching**: Aggregates papers from Semantic Scholar, arXiv, and CORE.
- **Deduplication**: Merges duplicate results based on DOI and Title.
- **Interactive UI**: Streamlit-based interface for filtering and selecting papers.
- **Bulk Download**: Asynchronously downloads selected open-access PDFs.
- **Ethical**: Fetches only open-access content.

## Setup

1.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```

2.  Run the application:
    ```bash
    streamlit run app.py
    ```

## APIs Used

- **Semantic Scholar API**: For paper metadata and open-access links.
- **arXiv API**: For preprints and physics/CS/math papers.
- **CORE API**: For open-access research papers.

## Ethical Compliance

This tool strictly adheres to the terms of service of the APIs used. It does not bypass paywalls and only downloads content that is flagged as open access or provided via direct PDF links from the respective repositories.
