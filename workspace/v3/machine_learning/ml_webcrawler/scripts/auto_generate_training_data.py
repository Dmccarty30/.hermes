import json

# Load training data
with open("v3/ml_webcrawler/data/training_data.json", "r") as f:
    data = json.load(f)

training_data = []

# Define field mappings to entity types
FIELD_MAPPINGS = {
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
    "dispatch rules": "DISPATCH",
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

def create_training_example(job):
    # Create text string combining relevant fields
    text_parts = []
    for field in job:
        if field in FIELD_MAPPINGS and job[field]:
            text_parts.append(f"{field}: {job[field]}")
    text = ", ".join(text_parts)
    
    # Create entity annotations
    entities = []
    current_pos = 0
    for field in job:
        if field in FIELD_MAPPINGS and job[field]:
            field_text = f"{field}: {job[field]}"
            start = text.find(field_text)
            if start != -1:
                # Entity spans the value portion only
                value_start = start + len(field) + 2
                value_end = value_start + len(str(job[field]))
                entities.append((value_start, value_end, FIELD_MAPPINGS[field]))
                current_pos = value_end
    
    return (text, {"entities": entities})

# Process all job postings
for job in data:
    training_data.append(create_training_example(job))

# Save as training data for SpaCy
with open("v3/ml_webcrawler/data/spacy_training_data.json", "w") as f:
    json.dump(training_data, f, indent=4)
