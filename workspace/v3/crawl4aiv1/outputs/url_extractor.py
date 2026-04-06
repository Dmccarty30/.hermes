import json
import re
import argparse
from urllib.parse import urlparse
from typing import List, Set
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('url_extractor.log'),
        logging.StreamHandler()
    ]
)

# Define job-related keywords
JOB_KEYWORDS = [
    'job', 'career', 'employment', 'hire', 'hiring', 'recruit',
    'opportunity', 'position', 'vacancy', 'apply', 'application',
    'work', 'opening', 'posting', 'search', 'board', 'listings',
    'careers', 'recruitment', 'staffing', 'placement', 'talent',
    'resume', 'cv', 'interview', 'headhunt', 'headhunter'
]

class URLExtractor:
    def __init__(self, input_file: str, output_file: str):
        self.input_file = input_file
        self.output_file = output_file
        self.unique_urls: Set[str] = set()

    def is_job_related_url(self, url: str) -> bool:
        """Check if URL is job-related using multiple strategies."""
        url_lower = url.lower()
        
        # Check for keywords in URL path
        parsed = urlparse(url_lower)
        path_parts = parsed.path.split('/')
        
        # Check for keywords in domain and path
        for keyword in JOB_KEYWORDS:
            if keyword in url_lower:
                return True
        
        # Check common job board domains
        common_job_domains = [
            'indeed', 'linkedin', 'glassdoor', 'monster',
            'careerbuilder', 'ziprecruiter', 'simplyhired'
        ]
        
        if any(domain in parsed.netloc for domain in common_job_domains):
            return True
            
        return False

    def extract_urls(self, text: str) -> List[str]:
        """Extract all URLs from text using regex."""
        url_pattern = re.compile(
            r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
        )
        return url_pattern.findall(text)

    def process_file(self):
        """Process the input JSON file and extract job-related URLs."""
        try:
            with open(self.input_file, 'r', encoding='utf-8') as file:
                data = json.load(file)
                
            if isinstance(data, str):
                data = json.loads(data)

            total_urls = 0
            for item in data:
                content = item.get('content', '') if isinstance(item, dict) else item
                urls = self.extract_urls(content)
                total_urls += len(urls)
                
                for url in urls:
                    if self.is_job_related_url(url):
                        self.unique_urls.add(url)

            logging.info(f"Processed {total_urls} URLs total")
            self.save_results()

        except Exception as e:
            logging.error(f"Error processing file: {str(e)}")

    def save_results(self):
        """Save the filtered URLs to the output file."""
        if not self.unique_urls:
            logging.info("No job-related URLs found")
            return

        try:
            with open(self.output_file, 'w', encoding='utf-8') as file:
                file.write("# Job-Related URLs\n\n")
                for url in sorted(self.unique_urls):
                    file.write(f"{url}\n")
            
            logging.info(f"Saved {len(self.unique_urls)} unique URLs to {self.output_file}")

        except Exception as e:
            logging.error(f"Error saving results: {str(e)}")

def main():
    parser = argparse.ArgumentParser(
        description='Extract job-related URLs from JSON crawl results'
    )
    parser.add_argument(
        'input_file',
        type=str,
        help='Path to input JSON file with crawl results'
    )
    parser.add_argument(
        '-o', '--output',
        type=str,
        default='filtered_urls.txt',
        help='Output file path (default: filtered_urls.txt)'
    )
    
    args = parser.parse_args()
    
    extractor = URLExtractor(args.input_file, args.output)
    extractor.process_file()

if __name__ == '__main__':
    main()
