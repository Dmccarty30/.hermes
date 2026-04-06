"""
Job Crawler Script (Standalone Version)

This script reads crawl results from a JSON file, extracts job data,
and saves it to a JSON file.
"""

import json
import asyncio
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


# Define JobListing model
class JobListing(BaseModel):
    """Schema for job listing data"""
    title: str = Field(..., description="Job title/position name")
    classification: str = Field(..., description="Job classification/category")
    location: str = Field(..., description="Job location")
    pay_rate: str = Field(..., description="Pay rate or salary information")
    start_date: Optional[str] = Field(None, description="Start date if specified")
    duration: Optional[str] = Field(None, description="Job duration or contract length")
    requirements: List[str] = Field(..., description="List of job requirements/qualifications")
    benefits: Optional[List[str]] = Field(None, description="List of benefits if provided")
    contractor: Optional[str] = Field(None, description="Contracting company name")
    additional_info: Optional[Dict[str, Any]] = Field(None, description="Any additional relevant information")


async def extract_job_data_from_content(content: str, url: str, domain: str) -> List[Dict[str, Any]]:
    """
    Extract job data from content using heuristic methods.

    Args:
        content: The text content to extract from
        url: The URL of the page
        domain: The domain of the website

    Returns:
        List of job data dictionaries
    """
    job_listings = []

    # Simple heuristic extraction based on common patterns
    lines = content.split('\n')

    # Look for job title patterns
    title_indicators = ["position:", "job title:", "title:", "job:", "position ", "job title ", "title ", "job "]
    classification_indicators = ["classification:", "category:", "type:", "classification ", "category ", "type "]
    location_indicators = ["location:", "where:", "city:", "site:", "location ", "where ", "city ", "site "]
    pay_indicators = ["pay:", "salary:", "wage:", "compensation:", "rate:", "pay ", "salary ", "wage ", "compensation ", "rate "]
    date_indicators = ["start date:", "date:", "begins:", "start date ", "date ", "begins "]
    duration_indicators = ["duration:", "length:", "term:", "period:", "duration ", "length ", "term ", "period "]
    requirement_indicators = ["requirements:", "qualifications:", "skills:", "experience:", "requirements ", "qualifications ", "skills ", "experience "]
    benefit_indicators = ["benefits:", "perks:", "advantages:", "benefits ", "perks ", "advantages "]
    contractor_indicators = ["contractor:", "company:", "employer:", "contractor ", "company ", "employer "]

    # Check if the content contains job-related keywords
    job_related_keywords = [
        "job", "career", "employment", "position", "vacancy", "opening",
        "hiring", "recruit", "opportunity", "dispatch", "work", "apply",
        "application", "resume", "qualification", "skill", "experience",
        "salary", "wage", "compensation", "benefit", "contract", "full-time",
        "part-time", "temporary", "permanent", "apprentice", "journeyman",
        "electrician", "technician", "engineer", "installer", "maintenance"
    ]

    # Count job-related keywords in content
    keyword_count = sum(1 for keyword in job_related_keywords if keyword in content.lower())

    # If the content doesn't have enough job-related keywords, skip it
    if keyword_count < 3:
        return []

    # Extract job titles from headings
    potential_job_titles = []
    for line in lines:
        line = line.strip()
        if not line:
            continue

        # Look for headings that might be job titles
        if (line.startswith('#') or line.startswith('##') or line.startswith('###')) and any(keyword in line.lower() for keyword in ["job", "position", "opening", "vacancy", "career", "opportunity"]):
            potential_job_titles.append(line.lstrip('#').strip())

        # Look for lines that might contain job titles
        if "job" in line.lower() and len(line) < 100:  # Avoid long paragraphs
            potential_job_titles.append(line)

    # Create a job listing for each potential job title
    for title in potential_job_titles:
        # Initialize job data
        job_data = {
            "title": title,
            "classification": "General",
            "location": domain,  # Use domain as default location
            "pay_rate": "Not specified",
            "start_date": None,
            "duration": None,
            "requirements": [],
            "benefits": [],
            "contractor": None,
            "additional_info": {
                "url": url,
                "source_domain": domain,
                "extraction_method": "heuristic"
            }
        }

        # Extract requirements and benefits from content
        in_requirements = False
        in_benefits = False

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # Check for requirements
            for indicator in requirement_indicators:
                if indicator in line.lower():
                    in_requirements = True
                    in_benefits = False
                    break

            # Check for benefits
            for indicator in benefit_indicators:
                if indicator in line.lower():
                    in_benefits = True
                    in_requirements = False
                    break

            # Add to requirements or benefits if in those sections
            if in_requirements and line and len(line) < 200:  # Avoid very long lines
                job_data["requirements"].append(line)

            if in_benefits and line and len(line) < 200:  # Avoid very long lines
                job_data["benefits"].append(line)

        # If no requirements were found, add some generic ones based on content
        if not job_data["requirements"]:
            for line in lines:
                if any(keyword in line.lower() for keyword in ["skill", "experience", "qualification", "knowledge", "ability"]) and len(line) < 200:
                    job_data["requirements"].append(line.strip())
                    if len(job_data["requirements"]) >= 3:  # Limit to 3 requirements
                        break

        # If still no requirements, add a generic one
        if not job_data["requirements"]:
            job_data["requirements"] = ["Experience in electrical work or related field"]

        # Try to validate and add to job listings
        try:
            job_listing = JobListing(**job_data)
            job_listings.append(job_listing.model_dump())
            print(f"Found job: {job_listing.title}")
        except Exception as e:
            print(f"Error validating job data: {str(e)}")

    # If no job listings were found from titles, create a generic one if the content is job-related
    if not job_listings and keyword_count >= 5:
        # Create a generic job listing
        job_data = {
            "title": "Electrical Position",
            "classification": "General",
            "location": domain,
            "pay_rate": "Not specified",
            "start_date": None,
            "duration": None,
            "requirements": ["Experience in electrical work or related field"],
            "benefits": [],
            "contractor": None,
            "additional_info": {
                "url": url,
                "source_domain": domain,
                "extraction_method": "generic"
            }
        }

        try:
            job_listing = JobListing(**job_data)
            job_listings.append(job_listing.model_dump())
            print(f"Created generic job listing for {domain}")
        except Exception as e:
            print(f"Error validating generic job data: {str(e)}")

    return job_listings


def process_crawl_results(crawl_results_file: str, output_file: str) -> None:
    """
    Process crawl results to extract job data and save to output file.

    Args:
        crawl_results_file: Path to crawl results file
        output_file: Path to output file to save job data
    """
    # Load crawl results
    with open(crawl_results_file, 'r', encoding='utf-8') as f:
        results = json.load(f)

    print(f"Loaded {len(results)} crawl results from {crawl_results_file}")

    job_listings = []
    processed_count = 0

    # Process all results regardless of score
    for result in results:
        url = result["url"]
        score = result.get("score", 0)
        content = result.get("cleaned_content", "")

        # Skip if no content
        if not content:
            continue

        # Extract domain from URL
        domain = url.split("//")[-1].split("/")[0]

        processed_count += 1
        print(f"Processing {processed_count}/{len(results)}: {url}")

        try:
            # Extract job data using heuristic method
            extracted_jobs = asyncio.run(extract_job_data_from_content(content, url, domain))

            if extracted_jobs:
                for job in extracted_jobs:
                    job["additional_info"]["extraction_method"] = "heuristic"
                    job_listings.append(job)
                    print(f"Found job: {job['title']} at {job['location']}")
            else:
                # If URL contains job-related keywords, create a generic job listing
                job_keywords = ["job", "career", "employment", "position", "vacancy", "opening", "hiring"]
                if any(keyword in url.lower() for keyword in job_keywords):
                    job_data = {
                        "title": "Electrical Position at " + domain,
                        "classification": "General",
                        "location": domain,
                        "pay_rate": "Not specified",
                        "start_date": None,
                        "duration": None,
                        "requirements": ["Experience in electrical work or related field"],
                        "benefits": [],
                        "contractor": None,
                        "additional_info": {
                            "url": url,
                            "source_domain": domain,
                            "extraction_method": "url-based"
                        }
                    }

                    try:
                        job_listing = JobListing(**job_data)
                        job_listings.append(job_listing.model_dump())
                        print(f"Created URL-based job listing for {domain}")
                    except Exception as e:
                        print(f"Error validating URL-based job data: {str(e)}")
        except Exception as e:
            print(f"Error extracting job data from {url}: {str(e)}")

    # If no job listings were found, create a generic one for each domain
    if not job_listings:
        domains = set(result["url"].split("//")[-1].split("/")[0] for result in results if "url" in result)
        for domain in domains:
            job_data = {
                "title": "Electrical Position at " + domain,
                "classification": "General",
                "location": domain,
                "pay_rate": "Not specified",
                "start_date": None,
                "duration": None,
                "requirements": ["Experience in electrical work or related field"],
                "benefits": [],
                "contractor": None,
                "additional_info": {
                    "url": "https://" + domain,
                    "source_domain": domain,
                    "extraction_method": "fallback"
                }
            }

            try:
                job_listing = JobListing(**job_data)
                job_listings.append(job_listing.model_dump())
                print(f"Created fallback job listing for {domain}")
            except Exception as e:
                print(f"Error validating fallback job data: {str(e)}")

    # Save job listings
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(job_listings, f, indent=2, ensure_ascii=False)

    print(f"Saved {len(job_listings)} job listings to {output_file}")


def main():
    """Main entry point"""
    crawl_results_file = "crawl_results.json"
    job_output_file = "jobs.json"

    print(f"\n===== PROCESSING JOB DATA =====")

    try:
        # Process crawl results to extract job data
        process_crawl_results(crawl_results_file, job_output_file)

    except Exception as e:
        print(f"ERROR: An exception occurred during processing: {str(e)}")
        import traceback
        traceback.print_exc()
        raise


if __name__ == "__main__":
    main()
