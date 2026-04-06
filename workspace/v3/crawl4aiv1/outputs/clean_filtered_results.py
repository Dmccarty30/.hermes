import json
from pathlib import Path
import sys
from typing import List, Dict, Optional
import logging

# Add the path to the crawl4ai package to the system path
sys.path.append(str(Path(__file__).parent.parent / "crawl4ai"))

from crawl4ai.models import CrawlResult

# Core keywords for job board detection
KEYWORDS = [
    'job board', 'job line', 'job calls', 'open calls',
    'posting', 'listings', 'job', 'jobs', 'contract',
    'dispatch', 'opencalls', 'jobboard', 'available jobs',
    'referral', 'referred', 'sign the books', 'book signing',
    're-sign', 're-signing', 're-sign information', 're-sign instructions',
    're-sign form', 're-sign the book', 're-signing the book',
    're-signing instructions', 're-signing form', 're-signing information',
    're-signing process', 're-signing guidelines', 're-signing procedure'
]

def extract_relevant_content(crawl_result: CrawlResult) -> Optional[Dict[str, any]]:
    """Extracts relevant content and links from a crawl result.

    Args:
        crawl_result: The crawl result to process

    Returns:
        Dictionary with url, content and links if relevant, None otherwise
    """
    relevant_content = crawl_result.fit_markdown or crawl_result.markdown
    relevant_links = [
        link for link_type in crawl_result.links
        for link in crawl_result.links[link_type]
        if any(keyword.lower() in link['text'].lower() for keyword in KEYWORDS)
    ]

    return {
        'url': crawl_result.url,
        'content': relevant_content,
        'links': relevant_links
    } if relevant_content or relevant_links else None

def clean_and_extract_content(input_dir: str, output_file: str) -> None:
    """Processes crawled data files and saves cleaned results.

    Args:
        input_dir: Directory containing crawled JSON files
        output_file: Path to save cleaned results
    """
    all_results: List[Dict[str, any]] = []
    input_path = Path(input_dir)

    for filename in input_path.glob("*.json"):
        try:
            with open(filename, "r", encoding="utf-8") as f:
                data = json.load(f)
                crawl_result = CrawlResult(**data)
                if result := extract_relevant_content(crawl_result):
                    all_results.append(result)
        except Exception as e:
            logging.error(f"Error processing {filename}: {e}")

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(all_results, f, indent=2, ensure_ascii=False)
    logging.info(f"Saved cleaned and extracted content to {output_file}")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    input_dir = Path("v3/crawl4ai/outputs/crawled")
    output_dir = Path("v3/crawl4ai/outputs/cleaned")
    output_dir.mkdir(parents=True, exist_ok=True)
    output_file = output_dir / "cleaned_output.json"
    clean_and_extract_content(input_dir, output_file)
