import json
from urllib.parse import urlsplit

# Load URL training data
with open(r"v3\machine_learning\ml_url_identifier\data\url_training_data.json", "r") as f:
    url_data = json.load(f)

# Define field mappings to entity types
CLASSIFICATION_MAPPING = {
    "contracts": "CONTRACTS",
    "job board": "JOB BOARD",
    "job calls": "JOB BOARD",
    "open calls": "JOB BOARD",
    "standing calls": "JOB BOARD",
    "job listings": "JOB BOARD",
    "job line": "JOB BOARD",
    "jobs": "JOB BOARD",
    "current job calls": "JOB BOARD",
    "job posting": "JOB BOARD",
    "available jobs": "JOB BOARD",
    "referral": "REFERRAL",
    "referral guidlines": "REFERRAL",
    "Referral Procedure": "REFERRAL",
    "book signing": "BOOK SIGNING",
    "book 1": "BOOK SIGNING",
    "book 2": "BOOK SIGNING",
    "sign the books": "BOOK SIGNING",
    "Update Out of Work Books": "BOOK SIGNING",
    "book sign": "BOOK SIGNING",
    "dispatch": "DISPATCH",
    "dispatch rules": "BOOK SIGNING",
    "re-sign": "RE-SIGN",
    "re-sign information": "RE-SIGN",
    "resign": "RE-SIGN",
    "re-sign online": "RE-SIGN",
    "update out of work books": "RE-SIGN",
    "Wage Rates": "WAGE",
    "Constitution/Bylaws": "CONTRACTS",
    "contracts": "CONTRACTS",
    "Const./Bylaws": "CONTRACTS",
    "By-Law": "CONTRACTS",
    "Agreements": "CONTRACTS",
    "Outside Construction Contract": "CONTRACTS",
}

# Function to extract features from URLs
def extract_url_features(url):
    parsed_url = urlsplit(url)
    path_query = f"{parsed_url.path}{parsed_url.query}"
    return path_query

# Process URLs and map classifications
training_data = []
for entry in url_data:
    for label, url in entry.items():
        if label not in ["url", "platform"]:  # Skip non-URL fields
            text = extract_url_features(url)
            classification = CLASSIFICATION_MAPPING.get(label, "Miscellaneous")
            training_data.append({"text": text, "label": classification})

# Save processed data for training
with open("v3\machine_learning\ml_url_identifier\data\processed_training_data.json", "w") as f:
    json.dump(training_data, f, indent=4)

print("URL features extracted and classifications mapped. Data saved to 'processed_training_data.json'.")
