"""
Run Crawler Script

This script runs the crawler from deep_crawl.py to crawl URLs from a master list.
"""

import asyncio
import sys

async def main():
    """Main entry point"""
    try:
        # Import the crawl_urls function from deep_crawl.py
        sys.path.append('.')
        from crawl4ai.deep_crawl import crawl_urls
        
        input_file = "masters/master_urls.json"
        output_file = "crawl_results.json"
        
        # Run the crawler
        await crawl_urls(
            input_file=input_file,
            output_file=output_file,
            strategy="best-first"
        )
        
        print("\nCrawling completed successfully!")
        print(f"Results saved to {output_file}")
        print("Now you can run job_crawler_standalone.py to extract job data from the crawl results.")
        
    except Exception as e:
        print(f"ERROR: An exception occurred during crawling: {str(e)}")
        import traceback
        traceback.print_exc()
        raise


if __name__ == "__main__":
    asyncio.run(main())
