"""
Keyword-Based Deep Crawler Script using crawl4ai

This script uses the crawl4ai module to perform a deep crawl of a website,
prioritizing pages based on keyword relevance, and saves the results to a markdown file.
"""

import asyncio
import os
import time
from datetime import datetime
from typing import List, Dict, Any, Optional

# Import crawl4ai components
from crawl4ai import AsyncWebCrawler, CrawlerRunConfig
from crawl4ai.deep_crawling import BestFirstCrawlingStrategy
from crawl4ai.deep_crawling.filters import FilterChain, DomainFilter
from crawl4ai.deep_crawling.scorers import KeywordRelevanceScorer
from crawl4ai.content_scraping_strategy import LXMLWebScrapingStrategy


async def run_keyword_crawl(
    start_url: str,
    keywords: List[str],
    max_depth: int = 2,
    max_pages: int = 50,
    include_external: bool = False,
    output_file: str = "keyword_crawl_results.md",
    domain_filter: Optional[List[str]] = None
):
    """
    Perform a keyword-based deep crawl of a website and save results to a markdown file.
    
    Args:
        start_url: URL to start crawling from
        keywords: List of keywords to prioritize
        max_depth: Maximum depth to crawl
        max_pages: Maximum number of pages to crawl
        include_external: Whether to include external links
        output_file: Path to output markdown file
        domain_filter: List of domains to allow (if None, will use domain from start_url)
    """
    print(f"Starting keyword-based deep crawl of {start_url}")
    print(f"Keywords: {keywords}")
    print(f"Max depth: {max_depth}, Max pages: {max_pages}")
    
    # Parse domain for filtering if domain_filter not provided
    if domain_filter is None:
        from urllib.parse import urlparse
        domain = urlparse(start_url).netloc
        domain_filter = [domain]
    
    # Set up filter chain with domain filter
    filter_chain = FilterChain([DomainFilter(allowed_domains=domain_filter)])
    
    # Set up keyword scorer
    scorer = KeywordRelevanceScorer(keywords=keywords, weight=0.7)
    
    # Configure BestFirstCrawlingStrategy
    strategy = BestFirstCrawlingStrategy(
        max_depth=max_depth,
        max_pages=max_pages,
        include_external=include_external,
        filter_chain=filter_chain,
        url_scorer=scorer
    )
    
    # Configure crawler
    config = CrawlerRunConfig(
        deep_crawl_strategy=strategy,
        scraping_strategy=LXMLWebScrapingStrategy(),
        verbose=True,
        stream=True  # Enable streaming for BestFirstCrawlingStrategy
    )
    
    # Store results
    results = []
    start_time = time.perf_counter()
    
    # Run crawler
    async with AsyncWebCrawler() as crawler:
        async for result in await crawler.arun(url=start_url, config=config):
            depth = result.metadata.get("depth", 0)
            score = result.metadata.get("score", 0)
            
            # Extract title from metadata or try to find it in content
            title = result.metadata.get("title", "Unknown")
            
            # Store result data
            result_data = {
                "url": result.url,
                "title": title,
                "depth": depth,
                "score": score,
                "content": result.markdown if hasattr(result, "markdown") else ""
            }
            
            results.append(result_data)
            print(f"Crawled: {result.url} (Depth: {depth}, Score: {score:.2f})")
    
    elapsed = time.perf_counter() - start_time
    print(f"Crawl completed in {elapsed:.2f} seconds")
    print(f"Crawled {len(results)} pages")
    
    # Sort results by score (highest first)
    results.sort(key=lambda x: x.get("score", 0), reverse=True)
    
    # Save results to markdown file
    save_results_to_markdown(results, output_file, keywords)
    print(f"Results saved to {output_file}")
    
    return results


def save_results_to_markdown(results: List[Dict[str, Any]], output_file: str, keywords: List[str]):
    """
    Save crawl results to a markdown file.
    
    Args:
        results: List of crawl results
        output_file: Path to output markdown file
        keywords: List of keywords used for crawling
    """
    # Create directory if it doesn't exist
    os.makedirs(os.path.dirname(output_file) if os.path.dirname(output_file) else ".", exist_ok=True)
    
    with open(output_file, "w", encoding="utf-8") as f:
        # Write header
        f.write(f"# Keyword-Based Deep Crawl Results\n\n")
        f.write(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write(f"Keywords: {', '.join(keywords)}\n\n")
        f.write(f"Total pages crawled: {len(results)}\n\n")
        
        # Write results sorted by score
        f.write("## Pages by Relevance Score\n\n")
        
        for i, result in enumerate(results):
            url = result.get("url", "")
            title = result.get("title", "Unknown")
            depth = result.get("depth", 0)
            score = result.get("score", 0)
            
            f.write(f"### {i+1}. [{title}]({url})\n\n")
            f.write(f"- URL: {url}\n")
            f.write(f"- Depth: {depth}\n")
            f.write(f"- Relevance Score: {score:.2f}\n")
            f.write("\n")
            
            # Include a snippet of content (first 200 chars)
            content = result.get("content", "")
            if content:
                snippet = content[:200] + "..." if len(content) > 200 else content
                f.write("#### Content Preview\n\n")
                f.write(f"{snippet}\n\n")
            
            f.write("---\n\n")
        
        # Also group results by depth
        f.write("## Pages by Depth\n\n")
        
        # Group results by depth
        results_by_depth = {}
        for result in results:
            depth = result.get("depth", 0)
            if depth not in results_by_depth:
                results_by_depth[depth] = []
            results_by_depth[depth].append(result)
        
        # Write results by depth
        for depth, depth_results in sorted(results_by_depth.items()):
            f.write(f"### Depth {depth} ({len(depth_results)} pages)\n\n")
            
            # Sort by score within each depth
            depth_results.sort(key=lambda x: x.get("score", 0), reverse=True)
            
            for result in depth_results:
                url = result.get("url", "")
                title = result.get("title", "Unknown")
                score = result.get("score", 0)
                
                f.write(f"- [{title}]({url}) - Score: {score:.2f}\n")
            
            f.write("\n")


async def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Keyword-Based Deep Crawler using crawl4ai")
    parser.add_argument("url", help="URL to crawl")
    parser.add_argument("--keywords", nargs="+", required=True, help="Keywords to prioritize pages")
    parser.add_argument("--depth", type=int, default=2, help="Maximum crawl depth")
    parser.add_argument("--max-pages", type=int, default=50, help="Maximum pages to crawl")
    parser.add_argument("--include-external", action="store_true", help="Include external links")
    parser.add_argument("--output", default="keyword_crawl_results.md", help="Output markdown file")
    parser.add_argument("--domains", nargs="+", help="Domains to allow (defaults to domain of start URL)")
    
    args = parser.parse_args()
    
    await run_keyword_crawl(
        start_url=args.url,
        keywords=args.keywords,
        max_depth=args.depth,
        max_pages=args.max_pages,
        include_external=args.include_external,
        output_file=args.output,
        domain_filter=args.domains
    )


if __name__ == "__main__":
    asyncio.run(main())
