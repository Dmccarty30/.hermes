"""
Example usage of the Ultimate Crawler

This script demonstrates how to use the Ultimate Crawler with different configurations.
"""

import asyncio
import os
import json
from v3.crawl4ai.crawlers.new.ultimate_crawler import UltimateCrawler, CrawlConfig
from crawl4ai import CacheMode

async def example_basic_crawl():
    """Basic crawl with default settings"""
    print("\n=== Running Basic Crawl Example ===")
    
    config = CrawlConfig(
        extraction_type="auto",
        browser_type="chromium",
        headless=True,
        cache_mode=CacheMode.READ_WRITE,
        verbose=True
    )
    
    crawler = UltimateCrawler(config)
    
    try:
        await crawler.start()
        urls = ["https://www.ibew125.com/index.cfm?zone=/unionactive/private_view_page.cfm&page=Job20Listings"]
        results = await crawler.crawl_urls(urls)
        
        print(f"Successfully crawled: {sum(1 for r in results if r.get('success', False))}")
        
        # Print some details from the first result
        if results and results[0].get("success"):
            print(f"Title: {results[0].get('title')}")
            print(f"Word count: {results[0].get('word_count')}")
            print(f"Markdown excerpt: {results[0].get('markdown')[:200]}...")
    finally:
        await crawler.close()

async def example_llm_extraction():
    """Example using LLM-based extraction"""
    print("\n=== Running LLM Extraction Example ===")
    
    # Check if API key is available
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("Skipping LLM example: OPENAI_API_KEY environment variable not set")
        return
    
    config = CrawlConfig(
        extraction_type="llm",
        llm_provider="openai/gpt-4o",
        llm_api_key=api_key,
        browser_type="chromium",
        headless=True,
        cache_mode=CacheMode.READ_WRITE,
        verbose=True
    )
    
    crawler = UltimateCrawler(config)
    
    try:
        await crawler.start()
        urls = ["https://ibew113.com/job-board/"]
        results = await crawler.crawl_urls(urls)
        
        print(f"Successfully crawled: {sum(1 for r in results if r.get('success', False))}")
        
        # Print extracted content if available
        if results and results[0].get("success") and results[0].get("extracted_content"):
            print("Extracted content:")
            extracted = results[0].get("extracted_content")
            if isinstance(extracted, list) and extracted:
                for item in extracted[:2]:  # Show first 2 items
                    print(json.dumps(item, indent=2))
            else:
                print(json.dumps(extracted, indent=2))
    finally:
        await crawler.close()

async def example_cosine_extraction():
    """Example using cosine similarity extraction"""
    print("\n=== Running Cosine Extraction Example ===")
    
    config = CrawlConfig(
        extraction_type="cosine",
        filter_query="job listings job calls employment opportunities",
        browser_type="chromium",
        headless=True,
        cache_mode=CacheMode.READ_WRITE,
        verbose=True
    )
    
    crawler = UltimateCrawler(config)
    
    try:
        await crawler.start()
        urls = ["https://www.ibew611.org/outside-daybook"]
        results = await crawler.crawl_urls(urls)
        
        print(f"Successfully crawled: {sum(1 for r in results if r.get('success', False))}")
        
        # Print extracted content if available
        if results and results[0].get("success") and results[0].get("extracted_content"):
            print("Extracted content:")
            extracted = results[0].get("extracted_content")
            if isinstance(extracted, list) and extracted:
                for item in extracted[:2]:  # Show first 2 items
                    print(json.dumps(item, indent=2))
            else:
                print(json.dumps(extracted, indent=2))
    finally:
        await crawler.close()

async def example_with_screenshots():
    """Example with screenshots enabled"""
    print("\n=== Running Screenshot Example ===")
    
    config = CrawlConfig(
        extraction_type="auto",
        browser_type="chromium",
        headless=True,
        cache_mode=CacheMode.READ_WRITE,
        take_screenshot=True,
        verbose=True
    )
    
    crawler = UltimateCrawler(config)
    
    try:
        await crawler.start()
        urls = ["https://www.ibew125.com/index.cfm?zone=/unionactive/private_view_page.cfm&page=Job20Listings"]
        results = await crawler.crawl_urls(urls)
        
        print(f"Successfully crawled: {sum(1 for r in results if r.get('success', False))}")
        print(f"Screenshots saved to: {crawler.output_dir}")
    finally:
        await crawler.close()

async def example_with_advanced_chunking():
    """Example with advanced chunking strategy"""
    print("\n=== Running Advanced Chunking Example ===")
    
    config = CrawlConfig(
        extraction_type="auto",
        browser_type="chromium",
        headless=True,
        cache_mode=CacheMode.READ_WRITE,
        chunking_method="sliding",
        chunk_size=300,
        chunk_overlap=100,
        verbose=True
    )
    
    crawler = UltimateCrawler(config)
    
    try:
        await crawler.start()
        urls = ["https://ibew113.com/job-board/"]
        results = await crawler.crawl_urls(urls)
        
        print(f"Successfully crawled: {sum(1 for r in results if r.get('success', False))}")
        
        # Print fit markdown excerpt
        if results and results[0].get("success") and results[0].get("fit_markdown"):
            print(f"Fit markdown excerpt: {results[0].get('fit_markdown')[:200]}...")
    finally:
        await crawler.close()

async def main():
    """Run all examples"""
    await example_basic_crawl()
    await example_llm_extraction()
    await example_cosine_extraction()
    await example_with_screenshots()
    await example_with_advanced_chunking()

if __name__ == "__main__":
    asyncio.run(main())
