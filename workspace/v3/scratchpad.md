import asyncio
import logging
from playwright.async_api import async_playwright
from tenacity import retry, stop_after_attempt, wait_exponential
from google.cloud import firestore

# ============================================================================
# LOGGING CONFIGURATION
# ============================================================================
# Set up logging to track script execution, errors, and important events
# Logs are written to both console and a 'scraper.log' file
logging.basicConfig(
    level=logging.INFO,  # Log INFO level and above (INFO, WARNING, ERROR, CRITICAL)
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',  # Include timestamp, logger name, level, and message
    filename='scraper.log'  # Write all logs to 'scraper.log' file
)
logger = logging.getLogger('playwright111')  # Create a logger instance named 'playwright111'

# ============================================================================
# PROXY CONFIGURATION
# ============================================================================
# These credentials connect to Bright Data's Scraping Browser, which allows
# rotating IP addresses and browser automation through a proxy service
AUTH = 'brd-customer-hl_482339a5-zone-scraping222_111:484fl5v89aaf'  # Bright Data authentication credentials
SBR_WS_CDP = f'wss://{AUTH}@brd.superproxy.io:9222'  # WebSocket endpoint for Chrome DevTools Protocol connection

# ============================================================================
# CONSTANTS
# ============================================================================
# The IBEW local number we're scraping jobs for
LOCAL_NUMBER = '111'

# ============================================================================
# RETRY DECORATOR
# ============================================================================
# This decorator automatically retries a function up to 3 times if it fails
# with exponential backoff (waiting 4-10 seconds between retries)
# This handles temporary network failures gracefully
@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
async def navigate(page, url):
    """
    Navigate to a URL and wait for the page to fully load.
    
    Args:
        page: Playwright page object
        url: The URL to navigate to
    
    The 'networkidle' parameter ensures we wait until the network is idle
    (no pending requests), meaning the page is fully loaded.
    Timeout is 120 seconds (120000 milliseconds).
    """
    await page.goto(url, wait_until='networkidle', timeout=120000)


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
async def scrape_jobs(page):
    """
    Extract job listings from the IBEW dispatch page.
    
    This function:
    1. Waits for the job listing elements to load
    2. Executes JavaScript in the browser to extract job data
    3. Returns a list of job dictionaries
    
    Args:
        page: Playwright page object
    
    Returns:
        List of dictionaries, each containing job details (company, class, location, etc.)
    """
    # Wait for the job element selector to appear on the page
    # Prevents errors if we try to scrape before page elements are loaded
    await page.wait_for_selector('div.dispatch_cms-item')
    
    # Execute JavaScript in the browser context to extract all job data
    # This is more efficient than Playwright scraping individual elements
    jobs = await page.evaluate('''
        () => {
            // Select all job elements matching the specific CSS selector for journeyman-lineman positions
            const jobElements = document.querySelectorAll('div.journeyman-lineman.dispatch-section div.dispatch_cms-item');
            
            // Convert NodeList to Array and map each job element to a data object
            return Array.from(jobElements).map(job => ({
                // Extract company name, fallback to 'N/A' if not found or empty
                company: job.querySelector('.company .dispatch-paragraph')?.innerText.trim() || 'N/A',
                
                // Extract job classification (e.g., "Journeyman Lineman")
                jobClass: job.querySelector('.class .dispatch-paragraph')?.innerText.trim() || 'N/A',
                
                // Extract job location
                location: job.querySelector('.locations .dispatch-paragraph p')?.innerText.trim() || 'N/A',
                
                // Extract wage information
                wage: job.querySelector('.wage .dispatch-paragraph')?.innerText.trim() || 'N/A',
                
                // Extract start date for the job
                startDate: job.querySelector('.startdate .dispatch-paragraph')?.innerText.trim() || 'N/A',
                
                // Extract job description and qualifications
                description: job.querySelector('.qual .dispatch-paragraph p')?.innerText.trim() || 'N/A'
            }));
        }
    ''')
    return jobs


# ============================================================================
# DATA VALIDATION AND SANITIZATION FUNCTIONS
# ============================================================================

def validate_job_data(job):
    """
    Validate that a job object has all required fields with valid data.
    
    A job is only valid if:
    - It has company, jobClass, and location fields
    - Each field contains a non-empty string
    
    Args:
        job: Dictionary containing job data
    
    Returns:
        Boolean - True if job is valid, False otherwise
    """
    required_fields = ['company', 'jobClass', 'location']
    
    # Check each required field exists, is a string, and is not empty after trimming
    return all(
        job.get(field) and  # Field exists
        isinstance(job[field], str) and  # Field is a string
        job[field].strip()  # Field has non-whitespace content
        for field in required_fields
    )


def sanitize_string(s):
    """
    Remove or replace special characters that could cause issues in document IDs.
    
    Firestore document IDs have restrictions - they can't contain certain
    special characters like /, \, ., #, $, [, ]. This function removes those.
    
    Args:
        s: String to sanitize
    
    Returns:
        Sanitized string with special characters replaced by underscores
    """
    # Return empty string if input is None or empty
    if not s:
        return ''
    
    # Replace problematic characters with underscores
    # This prevents "InvalidArgument" errors when creating Firestore document IDs
    return (s.replace('/', '_')
             .replace('\\', '_')
             .replace('.', '_')
             .replace('#', '_')
             .replace('$', '_')
             .replace('[', '_')
             .replace(']', '_')
             .replace(' ', '_'))


def generate_job_id(local_number, job_class, company):
    """
    Generate a unique identifier for a job listing.
    
    The ID is created by combining the local number, job class, and company name.
    This ensures each job has a unique, reproducible ID based on its characteristics.
    
    Args:
        local_number: IBEW local number (e.g., '111')
        job_class: Job classification (e.g., 'Journeyman Lineman')
        company: Employer company name
    
    Returns:
        String ID in format: "local_number-sanitized_job_class-sanitized_company"
        Example: "111-Journeyman_Lineman-ABC_Electric"
    """
    # Sanitize job class and company name to remove special characters
    sanitized_job_class = sanitize_string(job_class)
    sanitized_company = sanitize_string(company)
    
    # Construct and return the unique job ID
    return f"{local_number}-{sanitized_job_class}-{sanitized_company}"


# ============================================================================
# FIRESTORE DATABASE OPERATIONS
# ============================================================================

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
async def update_firestore(jobs):
    """
    Synchronize scraped job data with Firestore database.
    
    This function:
    1. Fetches all existing jobs for this local from Firestore
    2. Updates existing jobs or creates new ones with the freshly scraped data
    3. Deletes jobs that are no longer in the scraped list (outdated postings)
    4. Preserves timestamps for existing jobs and sets server timestamps for new ones
    
    Args:
        jobs: List of job dictionaries returned from scrape_jobs()
    """
    # Initialize Firestore async client pointing to 'journeyman-jobs' project
    db = firestore.AsyncClient(project='journeyman-jobs')
    
    # Set to track which job IDs are currently being scraped
    # Used later to identify and delete jobs that are no longer active
    current_job_ids = set()

    # ========================================================================
    # FETCH EXISTING JOBS FROM FIRESTORE
    # ========================================================================
    # Query Firestore for all jobs belonging to this local number
    query = db.collection('jobs').where('localNumber', '==', LOCAL_NUMBER)
    
    # Dictionary to store existing jobs: {job_id: job_data}
    existing_jobs = {}
    
    # Asynchronously iterate through all matching documents
    async for doc in query.stream():
        existing_jobs[doc.id] = doc.to_dict()  # Convert Firestore document to Python dict

    logger.info(f"Found {len(existing_jobs)} existing jobs in Firestore")

    # ========================================================================
    # UPDATE OR CREATE JOBS
    # ========================================================================
    for job in jobs:
        # Validate job data before processing
        if not validate_job_data(job):
            logger.warning(f"Invalid job data: {job}. Skipping.")
            continue  # Skip to next job if validation fails

        # Generate unique ID for this job
        job_id = generate_job_id(LOCAL_NUMBER, job['jobClass'], job['company'])
        
        # Add job ID to set of current jobs (used for cleanup later)
        current_job_ids.add(job_id)

        # Create the job data structure for Firestore
        # This includes all job details plus metadata (localNumber, jobId, timestamp)
        job_data = {
            'jobId': job_id,  # Unique identifier
            'localNumber': LOCAL_NUMBER,  # Which IBEW local this job belongs to
            'employer': job['company'],  # Company/employer name
            'jobClass': job['jobClass'],  # Job classification
            'location': job['location'],  # Job location
            'wage': job['wage'],  # Wage information
            'startDate': job['startDate'],  # When the job starts
            'description': job['description'],  # Job description and qualifications
        }

        # Get reference to the document in Firestore (doesn't create it yet)
        doc_ref = db.collection('jobs').document(job_id)

        if job_id in existing_jobs:
            # JOB ALREADY EXISTS: Update it with new data
            # Preserve the original timestamp (don't update it)
            job_data['timestamp'] = existing_jobs[job_id].get('timestamp')
            
            # Update the document with new job data
            await doc_ref.update(job_data)
            logger.info(f"Updated job {job_id}")
        else:
            # JOB IS NEW: Create it with server timestamp
            # SERVER_TIMESTAMP tells Firestore to use the server's current time
            job_data['timestamp'] = firestore.SERVER_TIMESTAMP
            
            # Create the new document with the job data
            await doc_ref.set(job_data)
            logger.info(f"Added new job {job_id}")

    # ========================================================================
    # DELETE OUTDATED JOBS
    # ========================================================================
    # Find jobs that were in Firestore but are no longer in the scrape results
    # These represent job postings that have been filled or removed
    for job_id in existing_jobs:
        if job_id not in current_job_ids:
            # This job was in Firestore but isn't in the latest scrape - delete it
            await db.collection('jobs').document(job_id).delete()
            logger.info(f"Deleted outdated job {job_id}")


# ============================================================================
# MAIN EXECUTION FUNCTION
# ============================================================================

async def run(pw):
    """
    Main script logic: connect to browser, scrape jobs, and update database.
    
    Args:
        pw: Playwright instance with chromium browser
    """
    logger.info('Starting script for Local 111')
    print('Connecting to Scraping Browser...')

    # Connect to the Bright Data Scraping Browser via WebSocket
    # This gives us a real browser with rotating IP addresses
    browser = await pw.chromium.connect_over_cdp(SBR_WS_CDP)
    
    try:
        # Create a new page/tab in the browser
        page = await browser.new_page()
        logger.info('Connected! Navigating to IBEW 111 dispatch page')
        print('Connected! Navigating to webpage')

        # Navigate to the IBEW Local 111 dispatch page
        await navigate(page, 'https://www.ibew111.org/dispatch')
        logger.info('Successfully navigated to IBEW 111 dispatch page')

        # ====================================================================
        # SCRAPE JOBS
        # ====================================================================
        # Extract all job listings from the dispatch page
        jobs = await scrape_jobs(page)
        logger.info(f'Successfully scraped {len(jobs)} jobs')
        print(f'Scraped {len(jobs)} jobs')

        # ====================================================================
        # UPDATE FIRESTORE DATABASE
        # ====================================================================
        # Synchronize the scraped jobs with Firestore
        # This will add new jobs, update existing ones, and remove outdated ones
        await update_firestore(jobs)
        logger.info('Firestore update completed')
        print('Firestore update completed')

        # ====================================================================
        # CAPTURE SCREENSHOT FOR VERIFICATION
        # ====================================================================
        # Take a full-page screenshot for manual verification and debugging
        # Helpful for seeing what was scraped and detecting any page layout changes
        await page.screenshot(path="page_screenshot.png", full_page=True)
        logger.info("Screenshot saved as 'page_screenshot.png'")
        print("Screenshot saved as 'page_screenshot.png'")

    except Exception as e:
        # If any error occurs, log it with full traceback and re-raise
        logger.error(f"Error during execution: {str(e)}", exc_info=True)
        print(f"Error: {str(e)}")
        raise
    finally:
        # Always close the browser connection, even if an error occurred
        await browser.close()
        logger.info('Browser closed')


# ============================================================================
# PLAYWRIGHT INITIALIZATION AND SCRIPT ENTRY POINT
# ============================================================================

async def main():
    """
    Initialize Playwright and run the main script.
    
    Playwright context manager handles browser lifecycle automatically.
    """
    # Create a Playwright instance and use it to run the script
    # The 'async with' ensures Playwright is properly shut down when done
    async with async_playwright() as playwright:
        await run(playwright)


if __name__ == '__main__':
    """
    Script entry point - runs when executed directly (not imported).
    
    Handles any uncaught exceptions at the top level.
    """
    try:
        # Run the async main() function from synchronous context
        asyncio.run(main())
    except Exception as e:
        # If something goes wrong, log it and exit with error code
        logger.error(f"Script failed: {str(e)}", exc_info=True)
        print(f"Script failed: {str(e)}")
        exit(1)  # Exit with code 1 to indicate failure


---
---
---

import asyncio
import logging
from playwright.async_api import async_playwright
from tenacity import retry, stop_after_attempt, wait_exponential
from google.cloud import firestore

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    filename='scraper.log'
)
logger = logging.getLogger('playwright111')

# Proxy Configuration
AUTH = 'brd-customer-hl_482339a5-zone-scraping222_111:484fl5v89aaf'
SBR_WS_CDP = f'wss://{AUTH}@brd.superproxy.io:9222'

# Local number
LOCAL_NUMBER = '111'

# Retry decorator for network operations
@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
async def navigate(page, url):
    await page.goto(url, wait_until='networkidle', timeout=120000)

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
async def scrape_jobs(page):
    await page.wait_for_selector('div.dispatch_cms-item')
    jobs = await page.evaluate('''
        () => {
            const jobElements = document.querySelectorAll('div.journeyman-lineman.dispatch-section div.dispatch_cms-item');
            return Array.from(jobElements).map(job => ({
                company: job.querySelector('.company .dispatch-paragraph')?.innerText.trim() || 'N/A',
                jobClass: job.querySelector('.class .dispatch-paragraph')?.innerText.trim() || 'N/A',
                location: job.querySelector('.locations .dispatch-paragraph p')?.innerText.trim() || 'N/A',
                wage: job.querySelector('.wage .dispatch-paragraph')?.innerText.trim() || 'N/A',
                startDate: job.querySelector('.startdate .dispatch-paragraph')?.innerText.trim() || 'N/A',
                description: job.querySelector('.qual .dispatch-paragraph p')?.innerText.trim() || 'N/A'
            }));
        }
    ''')
    return jobs

def validate_job_data(job):
    required_fields = ['company', 'jobClass', 'location']
    return all(job.get(field) and isinstance(job[field], str) and job[field].strip() for field in required_fields)

def sanitize_string(s):
    if not s:
        return ''
    return s.replace('/', '_').replace('\\', '_').replace('.', '_').replace('#', '_').replace('$', '_').replace('[', '_').replace(']', '_').replace(' ', '_')

def generate_job_id(local_number, job_class, company):
    sanitized_job_class = sanitize_string(job_class)
    sanitized_company = sanitize_string(company)
    return f"{local_number}-{sanitized_job_class}-{sanitized_company}"

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
async def update_firestore(jobs):
    db = firestore.AsyncClient(project='journeyman-jobs')
    current_job_ids = set()

    # Get existing jobs
    query = db.collection('jobs').where('localNumber', '==', LOCAL_NUMBER)
    existing_jobs = {}
    async for doc in query.stream():
        existing_jobs[doc.id] = doc.to_dict()

    logger.info(f"Found {len(existing_jobs)} existing jobs in Firestore")

    # Update or add jobs
    for job in jobs:
        if not validate_job_data(job):
            logger.warning(f"Invalid job data: {job}. Skipping.")
            continue

        job_id = generate_job_id(LOCAL_NUMBER, job['jobClass'], job['company'])
        current_job_ids.add(job_id)

        job_data = {
            'jobId': job_id,
            'localNumber': LOCAL_NUMBER,
            'employer': job['company'],
            'jobClass': job['jobClass'],
            'location': job['location'],
            'wage': job['wage'],
            'startDate': job['startDate'],
            'description': job['description'],
        }

        doc_ref = db.collection('jobs').document(job_id)

        if job_id in existing_jobs:
            # Preserve the original timestamp
            job_data['timestamp'] = existing_jobs[job_id].get('timestamp')
            await doc_ref.update(job_data)
            logger.info(f"Updated job {job_id}")
        else:
            # Set server timestamp for new jobs
            job_data['timestamp'] = firestore.SERVER_TIMESTAMP
            await doc_ref.set(job_data)
            logger.info(f"Added new job {job_id}")

    # Delete outdated jobs
    for job_id in existing_jobs:
        if job_id not in current_job_ids:
            await db.collection('jobs').document(job_id).delete()
            logger.info(f"Deleted outdated job {job_id}")

async def run(pw):
    logger.info('Starting script for Local 111')
    print('Connecting to Scraping Browser...')

    browser = await pw.chromium.connect_over_cdp(SBR_WS_CDP)
    try:
        page = await browser.new_page()
        logger.info('Connected! Navigating to IBEW 111 dispatch page')
        print('Connected! Navigating to webpage')

        await navigate(page, 'https://www.ibew111.org/dispatch')
        logger.info('Successfully navigated to IBEW 111 dispatch page')

        # Scrape jobs
        jobs = await scrape_jobs(page)
        logger.info(f'Successfully scraped {len(jobs)} jobs')
        print(f'Scraped {len(jobs)} jobs')

        # Update Firestore
        await update_firestore(jobs)
        logger.info('Firestore update completed')
        print('Firestore update completed')

        # Take screenshot for verification
        await page.screenshot(path="page_screenshot.png", full_page=True)
        logger.info("Screenshot saved as 'page_screenshot.png'")
        print("Screenshot saved as 'page_screenshot.png'")

    except Exception as e:
        logger.error(f"Error during execution: {str(e)}", exc_info=True)
        print(f"Error: {str(e)}")
        raise
    finally:
        await browser.close()
        logger.info('Browser closed')

async def main():
    async with async_playwright() as playwright:
        await run(playwright)

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except Exception as e:
        logger.error(f"Script failed: {str(e)}", exc_info=True)
        print(f"Script failed: {str(e)}")
        exit(1)