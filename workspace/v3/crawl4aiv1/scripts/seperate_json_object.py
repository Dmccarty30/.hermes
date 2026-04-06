import json

def extract_urls_from_json(json_data):
    urls = []
    # Recursively search for URLs in the JSON data
    def recursive_search(data):
        if isinstance(data, dict):
            for value in data.values():
                recursive_search(value)
        elif isinstance(data, list):
            for item in data:
                recursive_search(item)
        elif isinstance(data, str) and data.startswith(('http://', 'https://')):
            urls.append(data)
    
    recursive_search(json_data)
    return urls

def write_urls_to_md(urls, output_file_path):
    # Write the extracted URLs to a Markdown file
    with open(output_file_path, 'w') as file:
        for url in urls:
            file.write(f"* {url}\n")

if __name__ == "__main__":
    # Input JSON file path
    input_file_path = r"X:\Journeyman_Jobs\v3\data\crawled\master_outside_urls.json"
    
    # Output Markdown file path
    output_file_path = r"X:\Journeyman_Jobs\v3\data\crawled\master_outside_urls.md"
    
    # Load the JSON data from the input file
    with open(input_file_path, 'r') as file:
        json_data = json.load(file)
    
    # Extract URLs from the JSON data
    urls = extract_urls_from_json(json_data)
    
    # Write the URLs to the output Markdown file
    write_urls_to_md(urls, output_file_path)
    
    print(f"Extracted {len(urls)} URLs and saved to {output_file_path}")