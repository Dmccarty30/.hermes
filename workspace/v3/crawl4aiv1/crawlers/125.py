from crawl4ai import Crawler
import json

# Initialize the crawler
crawler = Crawler()

# Navigate to the job listings page
crawler.get('https://www.ibew125.com/index.cfm?zone=/unionactive/private_view_page.cfm&page=Job20Listings')

# List to hold all job data
jobs_list = []

# Function to extract job details from a job page
def extract_job_details():
    job_data = {
        'location': crawler.find_element('.location').text,
        'hourly_wage': crawler.find_element('.wage').text,
        'status': crawler.find_element('.status').text,
        'work_hours': crawler.find_element('.hours').text,
        'duties': crawler.find_element('.duties').text,
        'application_process': crawler.find_element('.application').text
    }
    return job_data

# Loop through each job card
while True:
    job_cards = crawler.find_elements('.resprow')
    for card in job_cards:
        link = card.find_element('a')
        href = link.get_attribute('href')
        crawler.get(href)
        
        # Extract job details
        job_data = extract_job_details()
        jobs_list.append(job_data)
        
        # Go back to the job listings page
        crawler.back()
    
    # Check for a next page button
    try:
        next_button = crawler.find_element('.next-page')
        if next_button.is_enabled():
            next_button.click()
        else:
            break
    except:
        break

# Save the data to a JSON file
with open('jobs_data.json', 'w') as f:
    json.dump(jobs_list, f, indent=4)

# Close the browser
crawler.quit()