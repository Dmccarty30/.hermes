"""
Sitemap Generator Script (Standalone Version)

This script crawls a URL and its internal links to generate a sitemap in markdown format.
It doesn't rely on crawl4ai to avoid circular import issues.
"""

import asyncio
import json
import os
import time
import re
from typing import List, Dict, Any, Set
from urllib.parse import urlparse, urljoin
import aiohttp
from bs4 import BeautifulSoup


async def fetch_url(session, url, timeout=30):
    """
    Fetch a URL using aiohttp.

    Args:
        session: aiohttp ClientSession
        url: URL to fetch
        timeout: Timeout in seconds

    Returns:
        Tuple of (url, html_content, status_code)
    """
    try:
        # Set headers to mimic a browser
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Cache-Control': 'max-age=0'
        }

        # Create a timeout context
        timeout_ctx = aiohttp.ClientTimeout(total=timeout)

        # Fetch the URL
        async with session.get(url, timeout=timeout_ctx, allow_redirects=True, headers=headers) as response:
            # Check if the response is successful
            if response.status == 200:
                # Check content type
                content_type = response.headers.get('Content-Type', '').lower()

                # Only process HTML content
                if 'text/html' in content_type or 'application/xhtml+xml' in content_type:
                    try:
                        html = await response.text()
                        if html:
                            return url, html, response.status
                        else:
                            print(f"Empty response from {url}")
                            return url, None, response.status
                    except UnicodeDecodeError:
                        print(f"Unicode decode error for {url}")
                        # Try with different encoding
                        try:
                            html = await response.read()
                            html = html.decode('utf-8', errors='ignore')
                            return url, html, response.status
                        except Exception as e:
                            print(f"Failed to decode content from {url}: {str(e)}")
                            return url, None, response.status
                else:
                    print(f"Skipping non-HTML content ({content_type}) from {url}")
                    return url, None, response.status
            else:
                print(f"HTTP error {response.status} for {url}")
                return url, None, response.status
    except aiohttp.ClientConnectorError as e:
        print(f"Connection error for {url}: {str(e)}")
        return url, None, 0
    except aiohttp.ClientError as e:
        print(f"Client error for {url}: {str(e)}")
        return url, None, 0
    except asyncio.TimeoutError:
        print(f"Timeout error for {url}")
        return url, None, 0
    except Exception as e:
        print(f"Error fetching {url}: {str(e)}")
        return url, None, 0


def extract_links(html, base_url):
    """
    Extract links from HTML content.

    Args:
        html: HTML content
        base_url: Base URL for resolving relative links

    Returns:
        Tuple of (internal_links, external_links)
    """
    if not html:
        return [], []

    soup = BeautifulSoup(html, 'html.parser')
    base_domain = urlparse(base_url).netloc

    internal_links = []
    external_links = []

    for a_tag in soup.find_all('a', href=True):
        href = a_tag['href']

        # Skip empty links, javascript, and anchors
        if not href or href.startswith('javascript:') or href.startswith('#'):
            continue

        # Resolve relative URLs
        absolute_url = urljoin(base_url, href)

        # Remove fragments
        absolute_url = absolute_url.split('#')[0]

        # Skip non-http(s) URLs
        if not absolute_url.startswith(('http://', 'https://')):
            continue

        # Check if internal or external
        url_domain = urlparse(absolute_url).netloc
        if url_domain == base_domain:
            internal_links.append(absolute_url)
        else:
            external_links.append(absolute_url)

    return internal_links, external_links


def extract_title(html):
    """
    Extract title from HTML content.

    Args:
        html: HTML content

    Returns:
        Page title or URL path if title not found
    """
    if not html:
        return "Unknown"

    soup = BeautifulSoup(html, 'html.parser')
    title_tag = soup.find('title')

    if title_tag and title_tag.string:
        return title_tag.string.strip()

    return "Unknown"


async def crawl_site(start_url, max_depth=2, max_pages=100):
    """
    Crawl a website and generate a sitemap.

    Args:
        start_url: URL to start crawling from
        max_depth: Maximum depth to crawl
        max_pages: Maximum number of pages to crawl

    Returns:
        Dictionary containing crawl results
    """
    print(f"Starting crawl of {start_url}")

    # Parse domain from start URL
    parsed_url = urlparse(start_url)
    domain = parsed_url.netloc

    # Initialize data structures
    visited = set()
    to_visit = [(start_url, 0)]  # (url, depth)
    results = []

    # Create aiohttp session
    async with aiohttp.ClientSession() as session:
        while to_visit and len(visited) < max_pages:
            # Get next URL to visit
            url, depth = to_visit.pop(0)

            # Skip if already visited or depth exceeded
            if url in visited or depth > max_depth:
                continue

            print(f"Crawling {url} (Depth: {depth})")

            # Mark as visited
            visited.add(url)

            # Fetch URL
            url, html, status = await fetch_url(session, url)

            if html:
                # Extract title
                title = extract_title(html)

                # Extract links
                internal_links, external_links = extract_links(html, url)

                # Add result
                result = {
                    "url": url,
                    "title": title,
                    "depth": depth,
                    "status": status,
                    "internal_links": internal_links,
                    "external_links": external_links
                }

                results.append(result)

                # Add internal links to visit queue
                if depth < max_depth:
                    for link in internal_links:
                        if link not in visited:
                            to_visit.append((link, depth + 1))

    print(f"Crawl completed. Visited {len(visited)} pages.")
    return {
        "domain": domain,
        "total_pages": len(results),
        "pages": results
    }


def generate_sitemap_markdown(crawl_results, output_file):
    """
    Generate a markdown sitemap from crawl results.

    Args:
        crawl_results: Dictionary containing crawl results
        output_file: Path to output markdown file
    """
    domain = crawl_results["domain"]
    total_pages = crawl_results["total_pages"]
    pages = crawl_results["pages"]

    # Build hierarchical structure
    structure = {}

    for page in pages:
        url = page["url"]
        title = page["title"]
        path = urlparse(url).path

        if not path:
            path = "/"

        # Add to structure
        add_to_structure(structure, path.split("/"), url, title)

    # Write markdown file
    with open(output_file, 'w', encoding='utf-8') as f:
        # Write header
        f.write(f"# Sitemap for {domain}\n\n")
        f.write(f"Generated on: {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write(f"Total pages: {total_pages}\n\n")

        # Write hierarchical structure
        f.write("## Site Structure\n\n")
        write_structure(f, structure, 0)

        # Write flat list of all pages
        f.write("\n## All Pages\n\n")
        for page in sorted(pages, key=lambda x: x["url"]):
            f.write(f"- [{page['title']}]({page['url']}) (Depth: {page['depth']})\n")


def add_to_structure(structure, path_parts, url, title):
    """
    Add a URL to the hierarchical structure.

    Args:
        structure: Structure dictionary to update
        path_parts: Path parts for hierarchical organization
        url: URL to add
        title: Page title
    """
    # Remove empty parts
    path_parts = [p for p in path_parts if p]

    if not path_parts:
        # Root page
        if "root" not in structure:
            structure["root"] = {
                "url": url,
                "title": title,
                "children": {}
            }
        return

    current = structure
    for i, part in enumerate(path_parts):
        if not part:
            continue

        if i == len(path_parts) - 1:
            # Last part, add the page
            if part not in current:
                current[part] = {
                    "url": url,
                    "title": title,
                    "children": {}
                }
        else:
            # Intermediate directory
            if part not in current:
                current[part] = {
                    "children": {}
                }
            current = current[part]["children"]


def write_structure(f, structure, level):
    """
    Write hierarchical structure to markdown file.

    Args:
        f: File object to write to
        structure: Structure dictionary
        level: Current indentation level
    """
    indent = "  " * level

    if "root" in structure:
        root = structure["root"]
        f.write(f"{indent}- [{root['title']}]({root['url']}) (Root)\n")
        write_structure(f, root["children"], level + 1)

    for key, value in sorted(structure.items()):
        if key == "root":
            continue

        if "url" in value:
            f.write(f"{indent}- [{value['title']}]({value['url']})\n")
        else:
            f.write(f"{indent}- {key}/\n")

        if "children" in value and value["children"]:
            write_structure(f, value["children"], level + 1)


async def main():
    """Main entry point"""
    # Read URLs from input file
    input_file = "masters/master_urls.json"
    output_file = "sitemaps.md"

    try:
        with open(input_file, 'r') as f:
            if input_file.endswith('.json'):
                start_urls = json.load(f)
            else:
                start_urls = [line.strip() for line in f if line.strip()]

        print(f"Loaded {len(start_urls)} URLs from {input_file}")

        # Try up to 5 URLs
        max_urls_to_try = min(5, len(start_urls))
        success = False

        for i in range(max_urls_to_try):
            if i >= len(start_urls):
                break

            start_url = start_urls[i]
            print(f"\nAttempting to crawl URL {i+1}/{max_urls_to_try}: {start_url}")

            try:
                # Test connection first
                async with aiohttp.ClientSession() as session:
                    try:
                        async with session.get(start_url, timeout=10) as response:
                            if response.status == 200:
                                print(f"Connection successful: {start_url}")
                            else:
                                print(f"Connection failed with status {response.status}: {start_url}")
                                continue
                    except Exception as e:
                        print(f"Connection test failed: {start_url} - {str(e)}")
                        continue

                # Crawl site
                start_time = time.perf_counter()
                crawl_results = await crawl_site(
                    start_url=start_url,
                    max_depth=2,
                    max_pages=100
                )
                elapsed = time.perf_counter() - start_time

                # Check if we got any pages
                if crawl_results["total_pages"] > 0:
                    # Generate sitemap
                    generate_sitemap_markdown(crawl_results, output_file)

                    print(f"Sitemap generation completed in {elapsed:.2f} seconds")
                    print(f"Sitemap saved to {output_file}")
                    success = True
                    break
                else:
                    print(f"No pages were successfully crawled for {start_url}")
            except Exception as e:
                print(f"Error crawling {start_url}: {str(e)}")

        if not success:
            print("\nFailed to generate sitemap after trying multiple URLs")

    except Exception as e:
        print(f"ERROR: An exception occurred: {str(e)}")
        import traceback
        traceback.print_exc()
        raise


if __name__ == "__main__":
    asyncio.run(main())
