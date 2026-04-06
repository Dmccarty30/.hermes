"""
Deep Crawler Script using crawl4ai

This script uses the crawl4ai module to perform a deep crawl of a website
and saves the results to a markdown file.
"""

import asyncio
import os
import time
from datetime import datetime
from typing import List, Dict, Any

# Import crawl4ai components
from crawl4ai import AsyncWebCrawler, CrawlerRunConfig, CacheMode
from crawl4ai.content_scraping_strategy import LXMLWebScrapingStrategy
from crawl4ai.deep_crawling import BFSDeepCrawlStrategy
from crawl4ai.deep_crawling.filters import FilterChain, DomainFilter, URLPatternFilter
from crawl4ai.deep_crawling.scorers import KeywordRelevanceScorer


async def deep_crawl(
    start_url: str,
    max_depth: int = 2,
    max_pages: int = 50,
    include_external: bool = False,
    output_file: str = "deep_crawl_results.md",
    keywords: List[str] = None
):
    """
    Perform a deep crawl of a website and save results to a markdown file.
    
    Args:
        start_url: URL to start crawling from
        max_depth: Maximum depth to crawl
        max_pages: Maximum number of pages to crawl
        include_external: Whether to include external links
        output_file: Path to output markdown file
        keywords: List of keywords to prioritize (if using BestFirstCrawlingStrategy)
    """
    print(f"Starting deep crawl of {start_url}")
    print(f"Max depth: {max_depth}, Max pages: {max_pages}")
    
    # Parse domain for filtering
    from urllib.parse import urlparse
    domain = urlparse(start_url).netloc
    
    # Set up filters
    filters = []
    if not include_external:
        filters.append(DomainFilter(allowed_domains=[domain]))
    
    filter_chain = FilterChain(filters) if filters else None
    
    # Set up deep crawl strategy
    if keywords:
        # Use BestFirstCrawlingStrategy with keyword scorer if keywords are provided
        from crawl4ai.deep_crawling import BestFirstCrawlingStrategy
        scorer = KeywordRelevanceScorer(keywords=keywords, weight=0.7)
        strategy = BestFirstCrawlingStrategy(
            max_depth=max_depth,
            max_pages=max_pages,
            include_external=include_external,
            filter_chain=filter_chain,
            url_scorer=scorer
        )
        print(f"Using BestFirstCrawlingStrategy with keywords: {keywords}")
    else:
        # Use BFSDeepCrawlStrategy by default
        strategy = BFSDeepCrawlStrategy(
            max_depth=max_depth,
            max_pages=max_pages,
            include_external=include_external,
            filter_chain=filter_chain
        )
        print("Using BFSDeepCrawlStrategy")
    
    # Configure crawler
    config = CrawlerRunConfig(
        deep_crawl_strategy=strategy,
        scraping_strategy=LXMLWebScrapingStrategy(),
        verbose=True,
        cache_mode=CacheMode.BYPASS
    )
    
    # Run crawler
    start_time = time.perf_counter()
    results = []
    
    try:
        async with AsyncWebCrawler() as crawler:
            crawl_results = await crawler.arun(url=start_url, config=config)
            
            # Process results
            for result in crawl_results:
                depth = result.metadata.get("depth", 0)
                score = result.metadata.get("score", 0)
                
                results.append({
                    "url": result.url,
                    "title": result.metadata.get("title", "Unknown"),
                    "depth": depth,
                    "score": score,
                    "content": result.markdown.raw_markdown if hasattr(result.markdown, "raw_markdown") else result.markdown
                })
                
                print(f"Crawled: {result.url} (Depth: {depth})")
    
    except Exception as e:
        print(f"Error during crawling: {str(e)}")
        raise
    
    elapsed = time.perf_counter() - start_time
    print(f"Crawl completed in {elapsed:.2f} seconds")
    print(f"Crawled {len(results)} pages")
    
    # Save results to markdown file
    save_results_to_markdown(results, output_file)
    print(f"Results saved to {output_file}")
    
    return results


def save_results_to_markdown(results: List[Dict[str, Any]], output_file: str):
    """
    Save crawl results to a markdown file.
    
    Args:
        results: List of crawl results
        output_file: Path to output markdown file
    """
    # Create directory if it doesn't exist
    os.makedirs(os.path.dirname(output_file) if os.path.dirname(output_file) else ".", exist_ok=True)
    
    with open(output_file, "w", encoding="utf-8") as f:
        # Write header
        f.write(f"# Deep Crawl Results\n\n")
        f.write(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write(f"Total pages crawled: {len(results)}\n\n")
        
        # Group results by depth
        results_by_depth = {}
        for result in results:
            depth = result.get("depth", 0)
            if depth not in results_by_depth:
                results_by_depth[depth] = []
            results_by_depth[depth].append(result)
        
        # Write results by depth
        for depth, depth_results in sorted(results_by_depth.items()):
            f.write(f"## Depth {depth} ({len(depth_results)} pages)\n\n")
            
            for result in depth_results:
                url = result.get("url", "")
                title = result.get("title", "Unknown")
                score = result.get("score", 0)
                
                f.write(f"### [{title}]({url})\n\n")
                f.write(f"- URL: {url}\n")
                f.write(f"- Depth: {depth}\n")
                if score:
                    f.write(f"- Score: {score:.2f}\n")
                f.write("\n")
                
                # Include a snippet of content (first 200 chars)
                content = result.get("content", "")
                if content:
                    snippet = content[:200] + "..." if len(content) > 200 else content
                    f.write("#### Content Preview\n\n")
                    f.write(f"{snippet}\n\n")
                
                f.write("---\n\n")


async def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Deep Crawler using crawl4ai")
    parser.add_argument("url", help="URL to crawl")
    parser.add_argument("--depth", type=int, default=2, help="Maximum crawl depth")
    parser.add_argument("--max-pages", type=int, default=50, help="Maximum pages to crawl")
    parser.add_argument("--include-external", action="store_true", help="Include external links")
    parser.add_argument("--output", default="deep_crawl_results.md", help="Output markdown file")
    parser.add_argument("--keywords", nargs="+", help="Keywords to prioritize pages (uses BestFirstCrawlingStrategy)")
    
    args = parser.parse_args()
    
    await deep_crawl(
        start_url=args.url,
        max_depth=args.depth,
        max_pages=args.max_pages,
        include_external=args.include_external,
        output_file=args.output,
        keywords=args.keywords
    )


if __name__ == "__main__":
    asyncio.run(main())
