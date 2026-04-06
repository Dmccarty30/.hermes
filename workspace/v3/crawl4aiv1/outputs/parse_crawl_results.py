import re
import os
from urllib.parse import urlparse

# Define file paths
OUTPUT_FILE = 'X:\\v3\\clean_aggregated_crawl_results.md'
INPUT_FILE = 'X:\\v3\\aggregated_crawl_results.md'

# Keywords to filter URLs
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

# Patterns for headers and URLs
header_pattern = re.compile(r'^(#+\s+)(.+)')
header_url_pattern = re.compile(r'\[(.*?)\]\((https?://[^\s)]+)\)')
image_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.svg', '.webp', '.bmp', '.ico']

def extract_local_number(domain):
    """Extract the local number from domains like ibew5.org."""
    match = re.search(r'ibew(\d+)', domain, re.IGNORECASE)
    return match.group(1) if match else domain

def extract_urls(text: str) -> list:
    """Extracts all URLs from the text."""
    url_pattern = re.compile(r'https?://[^\s]+')
    return url_pattern.findall(text)

def contains_keywords(url: str, keywords: list) -> bool:
    """Checks if the URL contains any of the keywords."""
    url_lower = url.lower()
    return any(keyword.lower() in url_lower for keyword in keywords)

def main(input_file):
    with open(input_file, 'r', encoding='utf-8') as infile, \
         open(OUTPUT_FILE, 'w', encoding='utf-8') as outfile:

        outfile.write("# Filtered Sitemap\n\n")

        current_header = None
        header_written = False
        seen_urls = set()
        urls_by_local = {}

        for line in infile:
            line = line.strip()

            # Header detection
            header_match = header_pattern.match(line)
            if header_match:
                # Flush previous header's URLs
                if urls_by_local and current_header and header_written:
                    for local, url_list in urls_by_local.items():
                        outfile.write(f"\n## Local {local}\n\n")
                        for url in url_list:
                            outfile.write(f"<{url}>\n")

                # Parse new header
                header_prefix = header_match.group(1)
                header_text = header_match.group(2)
                url_in_header = header_url_pattern.search(header_text)
                if url_in_header:
                    clean_header = re.sub(r'\[(.+?)\]\(.+?\)', r'\1', header_text)
                    current_header = header_prefix + clean_header
                else:
                    current_header = header_prefix + header_text

                # Reset tracking
                header_written = False
                seen_urls = set()
                urls_by_local = {}

                # Include URL in header if present
                if url_in_header:
                    url = url_in_header.group(2)
                    if contains_keywords(url, KEYWORDS) and not any(url.lower().endswith(ext) for ext in image_extensions):
                        seen_urls.add(url)
                        local = extract_local_number(urlparse(url).netloc)
                        urls_by_local.setdefault(local, []).append(url)
                continue

            # Extract URLs from non-header lines
            urls = extract_urls(line)
            filtered = [
                u for u in urls
                if contains_keywords(u, KEYWORDS)
                and not any(u.lower().endswith(ext) for ext in image_extensions)
            ]

            if filtered and current_header:
                if not header_written:
                    outfile.write(f"{current_header}\n\n")
                    header_written = True
                for url in filtered:
                    if url not in seen_urls:
                        seen_urls.add(url)
                        local = extract_local_number(urlparse(url).netloc)
                        urls_by_local.setdefault(local, []).append(url)

        # Flush the last header's URLs
        if urls_by_local and current_header and header_written:
            for local, url_list in urls_by_local.items():
                outfile.write(f"\n## Local {local}\n\n")
                for url in url_list:
                    outfile.write(f"<{url}>\n")

    print(f"Filtered and grouped URLs saved to {OUTPUT_FILE}")

if __name__ == '__main__':
    if os.path.exists(INPUT_FILE):
        main(INPUT_FILE)
    else:
        print(f"Error: Input file {INPUT_FILE} not found")
