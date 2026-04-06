from crawl4ai import AsyncWebCrawler
import json
from crawl4ai import AsyncWebCrawler, CrawlerRunConfig
from crawl4ai.markdown_generation_strategy import DefaultMarkdownGenerator

async def main():
    async with AsyncWebCrawler() as crawler:
        # Specify the URL to crawl
        base_urls = ["https://www.ibew611.org/outside-daybook"]

        print("Base URLs:", base_urls)

        results = []  # List to store results
        # Configure markdown generation
        config = CrawlerRunConfig(
            markdown_generator=DefaultMarkdownGenerator(
                options={
                    "ignore_links": False,
                    "escape_html": True,
                    "body_width": 0
                }
            )
        )

        # Create markdown output
        markdown_output = "# Crawl Results\n\n"

        # Crawl the specified URL
        for base_url in base_urls:
            print(f"Crawling: {base_url}")
            if not (base_url.startswith("http://") or base_url.startswith("https://")):
                print(f"Error: Invalid URL: {base_url}")
                continue
            try:
                result = await crawler.arun(
                    url=base_url,
                    goal=f"Extract all of the HTML content associated with job board data {base_url}",
                    excluded_tags=['nav', 'footer'],
                    auto_retry=True,
                    config=config
                )
                if result:
                    print("Extracted Data:", result.extracted_content)
                    results.append({"url": base_url, "data": result.extracted_content})  # Store the result
                if result and result.markdown:
                    markdown_output += f"## {base_url}\n\n"
                    markdown_output += result.markdown + "\n\n"
                    print("Markdown content extracted successfully")
                else:
                    print(f"Error: Crawl result is None for {base_url}")
                    print(f"Error: No markdown content for {base_url}")
            except Exception as e:
                print(f"Error crawling {base_url}: {e}")
                markdown_output += f"## {base_url}\n\nError: {str(e)}\n\n"

        # Save all results to a single output file
        output_filename = 'v3/crawl4ai/outputs/611_crawl_results.json'
        with open(output_filename, 'w') as outfile:
            json.dump(results, outfile, indent=4)
        # Save all results to a markdown file
        output_filename = 'v3/crawl4ai/outputs/611_crawl_results.md'
        with open(output_filename, 'w', encoding='utf-8') as outfile:
            outfile.write(markdown_output)
        print(f"All results saved to {output_filename}")

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
