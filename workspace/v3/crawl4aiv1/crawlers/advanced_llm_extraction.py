import os
import json
import asyncio
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from crawl4ai import AsyncWebCrawler
from crawl4ai.extraction_strategy import LLMExtractionStrategy
from tenacity import retry, stop_after_attempt, wait_exponential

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

class AdvancedLLMExtractor:
    def __init__(self, api_key: str, provider: str = "openai/gpt-4o-mini"):
        self.api_key = api_key
        self.provider = provider
        self.extraction_instruction = """
        Analyze the job listing content and extract detailed information including:
        - Exact job title and classification
        - Location details
        - Pay rates and compensation
        - Start dates and duration
        - Specific requirements and qualifications
        - Benefits if mentioned
        - Contractor information
        - Any additional relevant details
        
        Ensure all numerical values (pay rates, dates) are preserved exactly as stated.
        Organize requirements and benefits as separate list items.
        """

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    async def extract_content(self, url: str) -> List[Dict[str, Any]]:
        """Extract job listings with retry mechanism"""
        async with AsyncWebCrawler(verbose=True) as crawler:
            try:
                result = await crawler.arun(
                    url=url,
                    extraction_strategy=LLMExtractionStrategy(
                        provider=self.provider,
                        api_token=self.api_key,
                        schema=JobListing.model_json_schema(),
                        extraction_type="schema",
                        instruction=self.extraction_instruction,
                        chunk_token_threshold=3000,
                        overlap_rate=0.2,
                        apply_chunking=True
                    ),
                    word_count_threshold=10,
                    excluded_tags=['nav', 'footer', 'header'],
                    remove_overlay_elements=True,
                    bypass_cache=True
                )

                # Parse and validate extracted content
                extracted_data = json.loads(result.extracted_content)
                validated_listings = []
                
                # Handle both single item and list responses
                listings = extracted_data if isinstance(extracted_data, list) else [extracted_data]
                
                for listing in listings:
                    try:
                        validated_listing = JobListing(**listing)
                        validated_listings.append(validated_listing.model_dump())
                    except Exception as e:
                        print(f"Validation error for listing: {e}")
                        continue

                return validated_listings

            except Exception as e:
                print(f"Extraction error: {e}")
                raise

    async def process_multiple_urls(self, urls: List[str]) -> Dict[str, List[Dict[str, Any]]]:
        """Process multiple URLs and combine results"""
        all_results = {}
        
        for url in urls:
            try:
                results = await self.extract_content(url)
                all_results[url] = results
                
                # Save incremental results
                self._save_results(url, results)
                
            except Exception as e:
                print(f"Failed to process {url}: {e}")
                all_results[url] = {"error": str(e)}
        
        return all_results

    def _save_results(self, url: str, results: List[Dict[str, Any]]):
        """Save results to file with timestamp"""
        import datetime
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"job_listings_{timestamp}.json"
        
        os.makedirs(".outputs", exist_ok=True)
        
        try:
            with open(f".outputs/{filename}", "w", encoding="utf-8") as f:
                json.dump({
                    "url": url,
                    "timestamp": timestamp,
                    "results": results
                }, f, indent=2)
        except Exception as e:
            print(f"Error saving results: {e}")


    if __name__ == "__main__":
        asyncio.run(main())