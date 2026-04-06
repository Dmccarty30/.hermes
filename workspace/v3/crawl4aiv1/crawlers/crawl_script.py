import asyncio
import json
import os
from pathlib import Path
import sys

# Add the path to the crawl4ai package to the system path
sys.path.append(str(Path(__file__).parent.parent / "crawl4ai"))

from crawl4ai.async_webcrawler import AsyncWebCrawler
from crawl4ai.extraction_strategy import NoExtractionStrategy
from crawl4ai.chunking_strategy import RegexChunking

async def crawl_urls(urls, output_dir):
    async with AsyncWebCrawler(
        # use_cached_html=True,
        # headless=False,
        # browser_type="firefox",
        # proxy="socks5://127.0.0.1:9050",
        # proxy_config={
        #     "server": "socks5://127.0.0.1:9050",
        #     "username": "user",
        #     "password": "password"
        # },
        verbose=True,
        # use_managed_browser=True,
        # user_data_dir=str(Path.home() / ".crawl4ai" / "browser-profile"),
    ) as crawler:
        for url_data in urls:
            url = url_data.get("website")
            if url:
                print(f"Crawling {url}")
                try:
                    result = await crawler.arun(
                        url=url,
                        word_count_threshold=1,
                        extraction_strategy=NoExtractionStrategy(),
                        chunking_strategy=RegexChunking(),
                        bypass_cache=False,
                        
                        # js_code="window.scrollTo(0, document.body.scrollHeight);",
                        # wait_for="document.readyState === 'complete'",
                        # simulate_user=True,
                        # magic=True,
                        # screenshot=True,
                        # process_iframes=True,
                        # remove_overlay_elements=True,
                        # log_console=True,
                        # delay_before_return_html=2,
                        # session_id="test_session",
                        # override_navigator=True,
                        # headers={"X-Custom-Header": "custom-value"},
                        # page_timeout=120000,
                    )
                    if result and result.success:
                        output_file = os.path.join(output_dir, f"{url_data.get('local_union', 'unknown')}.json")
                        with open(output_file, "w", encoding="utf-8") as f:
                            json.dump(result.dict(), f, indent=2, ensure_ascii=False)
                        print(f"Saved output to {output_file}")
                    else:
                        print(f"Failed to crawl {url}")
                except Exception as e:
                    print(f"Error crawling {url}: {e}")

async def main():
    # Specify the URL to crawl
    data = [
        {
            "website": "https://ibew113.com/job-board/",
            "local_union": "ibew113"
        }
    ]

    output_dir = r"v3/crawl4ai/outputs"
    os.makedirs(output_dir, exist_ok=True)

    await crawl_urls(data, output_dir)

if __name__ == "__main__":
    asyncio.run(main())