import json
from pathlib import Path

# Define job-related keywords
JOB_KEYWORDS = [
    'job', 'jobs', 'employment', 'career', 'hiring', 
    'dispatch', 'call', 'opencalls', 'jobboard', 'opportunity',
    'position', 'vacancy', 'opening', 'apply', 'application',
    'recruit', 'recruitment', 'posting', 'listing'
]

def filter_job_data(input_path, output_path):
    """Filter crawl results for job-related content"""
    with open(input_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    job_data = []
    
    for entry in data:
        if not entry['data']:
            continue
            
        try:
            content = json.loads(entry['data'])
            job_related = any(
                any(kw.lower() in item['content'].lower() for kw in JOB_KEYWORDS)
                for item in content
            )
            
            if job_related:
                job_data.append({
                    'url': entry['url'],
                    'content': [
                        item['content'] for item in content 
                        if any(kw.lower() in item['content'].lower() 
                               for kw in JOB_KEYWORDS)
                    ]
                })
        except json.JSONDecodeError:
            continue
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(job_data, f, indent=2)

if __name__ == '__main__':
    input_file = Path(__file__).parent / 'crawl_results.json'
    output_file = Path(__file__).parent / 'job_data.json'
    filter_job_data(input_file, output_file)
