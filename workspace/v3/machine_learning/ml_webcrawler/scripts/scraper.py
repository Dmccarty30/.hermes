import json
import spacy
import requests
from bs4 import BeautifulSoup
import argparse

def load_model():
    """Load the spaCy model"""
    return spacy.load("v3/ml_webcrawler/models/spacy_model")

def extract_job_data(doc):
    """Extract structured job data using the model"""
    job_data = {
        "company": None,
        "date_posted": None,
        "classification": None,
        "number_of_jobs": None,
        "location": None,
        "hours": None,
        "start_date": None,
        "wage": None,
        "start_time": None,
        "sub": None,
        "qualifications": [],
        "agreement": None,
        "title": None,
        "description": None,
        "shift": None,
        "city": None,
        "call_type": None,
        "jobs_requested": None,
        "worksite": None,
        "hourly_wage": None,
        "request_date": None,
        "notes": [],
        "date": None,
        "certifications": [],
        "work_type": None,
        "job_number": None,
        "benefits": None,
        "entities": []
    }
    
    # Extract entities
    for ent in doc.ents:
        job_data["entities"].append({
            "text": ent.text,
            "label": ent.label_,
            "start": ent.start_char,
            "end": ent.end_char
        })
        
        # Map specific entity types
        if ent.label_ == "COMPANY":
            job_data["company"] = ent.text
        elif ent.label_ == "DATE_POSTED":
            job_data["date_posted"] = ent.text
        elif ent.label_ == "CLASSIFICATION":
            job_data["classification"] = ent.text
        elif ent.label_ == "NUMBER_OF_JOBS":
            job_data["number_of_jobs"] = ent.text
        elif ent.label_ == "LOCATION":
            job_data["location"] = ent.text
        elif ent.label_ == "HOURS":
            job_data["hours"] = ent.text
        elif ent.label_ == "START_DATE":
            job_data["start_date"] = ent.text
        elif ent.label_ == "WAGE":
            job_data["wage"] = ent.text
        elif ent.label_ == "START_TIME":
            job_data["start_time"] = ent.text
        elif ent.label_ == "SUB":
            job_data["sub"] = ent.text
        elif ent.label_ == "QUALIFICATIONS":
            job_data["qualifications"].append(ent.text)
        elif ent.label_ == "AGREEMENT":
            job_data["agreement"] = ent.text
        elif ent.label_ == "JOB_TITLE":
            job_data["title"] = ent.text
        elif ent.label_ == "DESCRIPTION":
            job_data["description"] = ent.text
        elif ent.label_ == "SHIFT":
            job_data["shift"] = ent.text
        elif ent.label_ == "CALL_TYPE":
            job_data["call_type"] = ent.text
        elif ent.label_ == "JOBS_REQUESTED":
            job_data["jobs_requested"] = ent.text
        elif ent.label_ == "WORK_TYPE":
            job_data["work_type"] = ent.text
        elif ent.label_ == "JOB_NUMBER":
            job_data["job_number"] = ent.text
        elif ent.label_ == "NOTES":
            job_data["notes"].append(ent.text)
        elif ent.label_ == "CERTIFICATIONS":
            job_data["certifications"].append(ent.text)
            
    # Extract requirements from sentences
    for sent in doc.sents:
        if "require" in sent.text.lower() or "must" in sent.text.lower():
            job_data["qualifications"].append(sent.text)
            
    return job_data

def scrape_url(url, nlp):
    """Scrape and process a single URL"""
    try:
        response = requests.get(url)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Get main content (customize based on site structure)
        content = soup.find('div', class_='job-description') or soup.body
        text = content.get_text(separator='\n') if content else ""
        
        # Process with spaCy
        doc = nlp(text)
        return extract_job_data(doc)
        
    except Exception as e:
        print(f"Error processing {url}: {str(e)}")
        return None

def main(input_path, output_path):
    """Main function to process URLs and save results"""
    nlp = load_model()
    
    # Load URLs
    with open(input_path) as f:
        urls = json.load(f)
        
    results = []
    
    # Process each URL
    for url in urls:
        print(f"Processing: {url}")
        result = scrape_url(url, nlp)
        if result:
            result["url"] = url
            results.append(result)
            
    # Save results
    with open(output_path, 'w') as f:
        json.dump(results, f, indent=2)
        
    print(f"Saved results to {output_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("input", help="Path to input JSON file containing URLs")
    parser.add_argument("output", help="Path to output JSON file for results")
    args = parser.parse_args()
    
    main(args.input, args.output)
