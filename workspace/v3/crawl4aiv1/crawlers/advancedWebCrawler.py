import asyncio
from joblib import load
import spacy
from urllib.parse import quote
import os
import json
import logging
from crawl4ai.content_filter_strategy import BM25ContentFilter
from crawl4ai.extraction_strategy import CosineStrategy
from crawl4ai.async_webcrawler import AsyncWebCrawler

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    filename='v3/crawl4ai/scripts/crawler.log'
)
logger = logging.getLogger(__name__)

# Load ML models
url_classifier_model = load('v3/machine_learning/ml_url_identifier/models/nlp_model/url_classifier.joblib')
# Load spaCy model
web_crawler_model = spacy.load('v3/machine_learning/ml_webcrawler/models/spacy_model')

def ensure_string(data):
    """Convert various data types to string safely"""
    if isinstance(data, str):
        return data
    elif isinstance(data, (list, tuple)):
        logger.debug(f"Converting list to string: {data}")
        return ' '.join(str(item) for item in data)
    elif isinstance(data, dict):
        return json.dumps(data)
    elif data is None:
        return ''
    return str(data)

async def process_url(url, crawler):
    try:
        # Crawl the web page
        html_content = await crawler.arun(url)
        logger.info(f"Fetched content from {url}")

        # Filter content and ensure it's a string
        filter = BM25ContentFilter(user_query="job calls")
        filtered_content = filter.filter_content(html_content)
        filtered_content_str = ensure_string(filtered_content)
        logger.info(f"Filtered content from {url}")

        # Extract structured data
        extractor = CosineStrategy(semantic_filter="job calls")
        extracted_data = extractor.extract(url, filtered_content_str)
        
        # Debug the extracted data type and content
        logger.debug(f"Extracted data type: {type(extracted_data)}")
        logger.debug(f"Extracted data content: {extracted_data}")
        
        # Convert extracted data to string safely
        extracted_data_str = ensure_string(extracted_data)
        logger.info(f"Extracted data from {url}: {extracted_data_str[:100]}...")

        # Process text with spaCy model
        try:
            doc = web_crawler_model(extracted_data_str)
            entities = [ent.text for ent in doc.ents]
            logger.info(f"Extracted entities from {url}: {entities}")
        except Exception as e:
            logger.error(f"Error processing text with spaCy: {e}")
            entities = []

        return {
            "url": url,
            "filtered_content": filtered_content_str,
            "extracted_data": extracted_data_str,
            "entities": entities
        }
    except Exception as e:
        logger.error(f"Error processing {url}: {str(e)}", exc_info=True)
        return f"Error processing {url}: {e}"

async def main():
    try:
        # Initialize web crawler
        crawler = AsyncWebCrawler()
        await crawler.start()

        urls = [
            "https://www.ibew125.com/index.cfm?zone=/unionactive/private_view_page.cfm&page=Job20Listings"
        ]

        # Gather all tasks with error handling
        tasks = [process_url(url, crawler) for url in urls]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Ensure output directory exists
        output_dir = 'v3/crawl4ai/outputs'
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        # Save each result to a file
        for result in results:
            if isinstance(result, Exception):
                logger.error(f"Processing error: {result}")
                continue
            if not isinstance(result, dict):
                logger.error(f"Invalid result format: {result}")
                continue

            url = result['url']
            filename = os.path.join(output_dir, f"{quote(url, safe='')}__output.json")

            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(result, f, ensure_ascii=False, indent=4)
                logger.info(f"Saved output for {url} to {filename}")
            except Exception as e:
                logger.error(f"Error saving output for {url}: {e}")

    finally:
        # Close the crawler
        await crawler.close()

if __name__ == "__main__":
    asyncio.run(main())