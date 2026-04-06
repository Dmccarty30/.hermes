"""
Job Crawler Script

This script crawls URLs from a master list, identifies job-related pages,
extracts job data, and saves it to a JSON file.
"""

import asyncio
import json
from typing import List, Dict, Any, Optional
import html2text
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


# Helper function to set up HTML converter
def setup_html_converter() -> html2text.HTML2Text:
    """Initialize and configure HTML-to-text converter"""
    h2t = html2text.HTML2Text()
    h2t.ignore_links = True  # Ignore links in output
    h2t.ignore_images = True  # Ignore images in output
    return h2t


async def extract_job_data_from_content(content: str, url: str, domain: str) -> List[Dict[str, Any]]:
    """
    Extract job data from content using heuristic methods.
    This is a fallback when structured extraction fails.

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
    title_indicators = ["position:", "job title:", "title:", "job:"]
    classification_indicators = ["classification:", "category:", "type:"]
    location_indicators = ["location:", "where:", "city:", "site:"]
    pay_indicators = ["pay:", "salary:", "wage:", "compensation:", "rate:"]
    date_indicators = ["start date:", "date:", "begins:"]
    duration_indicators = ["duration:", "length:", "term:", "period:"]
    requirement_indicators = ["requirements:", "qualifications:", "skills:", "experience:"]
    benefit_indicators = ["benefits:", "perks:", "advantages:"]
    contractor_indicators = ["contractor:", "company:", "employer:"]

    # Initialize job data
    job_data = {
        "title": "Unknown Position",
        "classification": "General",
        "location": "Not specified",
        "pay_rate": "Not specified",
        "start_date": None,
        "duration": None,
        "requirements": [],
        "benefits": [],
        "contractor": None,
        "additional_info": {
            "url": url,
            "source_domain": domain
        }
    }

    # Extract data from content
    in_requirements = False
    in_benefits = False

    for line in lines:
        line = line.strip()
        if not line:
            continue

        # Check for title
        for indicator in title_indicators:
            if indicator in line.lower():
                job_data["title"] = line.split(indicator)[-1].strip()
                break

        # Check for classification
        for indicator in classification_indicators:
            if indicator in line.lower():
                job_data["classification"] = line.split(indicator)[-1].strip()
                break

        # Check for location
        for indicator in location_indicators:
            if indicator in line.lower():
                job_data["location"] = line.split(indicator)[-1].strip()
                break

        # Check for pay rate
        for indicator in pay_indicators:
            if indicator in line.lower():
                job_data["pay_rate"] = line.split(indicator)[-1].strip()
                break

        # Check for start date
        for indicator in date_indicators:
            if indicator in line.lower():
                job_data["start_date"] = line.split(indicator)[-1].strip()
                break

        # Check for duration
        for indicator in duration_indicators:
            if indicator in line.lower():
                job_data["duration"] = line.split(indicator)[-1].strip()
                break

        # Check for requirements
        for indicator in requirement_indicators:
            if indicator in line.lower():
                in_requirements = True
                in_benefits = False
                continue

        # Check for benefits
        for indicator in benefit_indicators:
            if indicator in line.lower():
                in_benefits = True
                in_requirements = False
                continue

        # Check for contractor
        for indicator in contractor_indicators:
            if indicator in line.lower():
                job_data["contractor"] = line.split(indicator)[-1].strip()
                break

        # Add to requirements or benefits if in those sections
        if in_requirements and line and not any(ind in line.lower() for ind in title_indicators + classification_indicators + location_indicators + pay_indicators + date_indicators + duration_indicators + benefit_indicators + contractor_indicators):
            job_data["requirements"].append(line)

        if in_benefits and line and not any(ind in line.lower() for ind in title_indicators + classification_indicators + location_indicators + pay_indicators + date_indicators + duration_indicators + requirement_indicators + contractor_indicators):
            job_data["benefits"].append(line)

    # If we found meaningful data, add it to the list
    if job_data["title"] != "Unknown Position" or job_data["requirements"] or job_data["location"] != "Not specified":
        try:
            job_listing = JobListing(**job_data)
            job_listings.append(job_listing.model_dump())
        except Exception as e:
            print(f"Error validating heuristically extracted job data: {str(e)}")

    return job_listings


def process_crawl_results(results: List[Dict[str, Any]], output_file: str) -> None:
    """
    Process crawl results to extract job data and save to output file.

    Args:
        results: List of crawl results
        output_file: Path to output file to save job data
    """
    job_listings = []

    for result in results:
        url = result["url"]
        score = result["score"]
        content = result["cleaned_content"]

        # Extract domain from URL
        domain = url.split("//")[-1].split("/")[0]

        # Only process pages with high relevance score
        if score > 0.3:
            try:
                # Extract job data using heuristic method
                extracted_jobs = asyncio.run(extract_job_data_from_content(content, url, domain))

                if extracted_jobs:
                    for job in extracted_jobs:
                        job["additional_info"]["extraction_method"] = "heuristic"
                        job_listings.append(job)
                        print(f"Found job: {job['title']} at {job['location']}")
            except Exception as e:
                print(f"Error extracting job data from {url}: {str(e)}")

    # Save job listings
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(job_listings, f, indent=2, ensure_ascii=False)

    print(f"Saved {len(job_listings)} job listings to {output_file}")


async def main():
    """Main entry point"""
    from crawl4ai.deep_crawl import crawl_urls

    input_file = "masters/master_urls.json"
    crawl_output_file = "crawl_results.json"
    job_output_file = "jobs.json"

    print(f"\n===== STARTING JOB CRAWLER =====")

    try:
        # Use crawl_urls from deep_crawl.py to crawl the URLs
        await crawl_urls(
            input_file=input_file,
            output_file=crawl_output_file,
            strategy="best-first"
        )

        # Load the crawl results
        with open(crawl_output_file, 'r', encoding='utf-8') as f:
            crawl_results = json.load(f)

        print(f"Loaded {len(crawl_results)} crawl results from {crawl_output_file}")

        # Process results to extract job data
        process_crawl_results(crawl_results, job_output_file)

    except Exception as e:
        print(f"ERROR: An exception occurred during crawling: {str(e)}")
        import traceback
        traceback.print_exc()
        raise


if __name__ == "__main__":
    asyncio.run(main())
