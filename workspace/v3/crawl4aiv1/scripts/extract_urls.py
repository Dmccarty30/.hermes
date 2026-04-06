import re
from urllib.parse import urlparse
#import os

def extract_local_number(domain):
    """
    Extract the local number from a domain like ibew5.org
    
    Args:
        domain (str): The domain name
        
    Returns:
        str: The local number if found, or the original domain if not found
    """
    # Try to find a number in domains like ibew5.org
    match = re.search(r'ibew(\d+)', domain, re.IGNORECASE)
    if match:
        return match.group(1)
    
    # If no match found, return the original domain
    return domain

def extract_urls_from_md(file_path):
    # Read the content of the Markdown file
    with open(file_path, 'r', encoding='utf-8') as file:
        content = file.read()

    # Use regex to find all URLs inside parentheses
    urls = re.findall(r'\((https?://[^\s]+)\)', content)

    return urls

def group_urls_by_local(urls):
    # Group URLs by their local number
    locals = {}
    for url in urls:
        domain = urlparse(url).netloc
        local_number = extract_local_number(domain)
        if local_number not in locals:
            locals[local_number] = []
        locals[local_number].append(url)
    
    return locals

def write_urls_to_file(urls, output_file_path):
    # Group URLs by local number
    locals = group_urls_by_local(urls)
    
    # Write the extracted URLs to a new file, grouped by local number
    with open(output_file_path, 'w', encoding='utf-8') as file:
        for local, local_urls in locals.items():
            file.write(f"## Local {local}\n\n")
            for url in local_urls:
                file.write(f"<{url}>\n")
            file.write('\n')

if __name__ == "__main__":
    # Path to the input Markdown file
    input_file_path = 'X:\\v3\\aggregated_crawl_results.md'
    
    # Path to the output file where URLs will be saved
    output_file_path = 'X:\\v3\\output_urls.txt'
    
    # Create outputs directory if it doesn't exist
   # os.makedirs('v3/crawl4ai/outputs', exist_ok=True)
    
    # Extract URLs from the Markdown file
    urls = extract_urls_from_md(input_file_path)
    
    # Write the URLs to the output file
    write_urls_to_file(urls, output_file_path)
    
    print(f"Extracted {len(urls)} URLs and saved to {output_file_path}")
