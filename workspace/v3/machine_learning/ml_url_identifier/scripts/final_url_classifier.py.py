from joblib import load
from urllib.parse import urlsplit
import json
from pathlib import Path

# Define absolute paths
model_path = Path("X:/Journeyman_Jobs/v3/machine_learning/ml_url_identifier/models/nlp_model/url_classifier.joblib")
input_path = Path("v3/machine_learning/ml_url_identifier/data/master_outside_urls.md")
output_path = Path("v3/crawl4ai/outputs/classified_urls.json")

# Ensure the output directory exists
output_path.parent.mkdir(parents=True, exist_ok=True)

# Load the trained model
if not model_path.exists():
    raise FileNotFoundError(f"Model file not found at {model_path}. Please train the model first.")
model = load(model_path)

# Function to extract features from a URL
def extract_url_features(url):
    parsed_url = urlsplit(url)
    path_query = f"{parsed_url.path}{parsed_url.query}"
    return path_query

# Function to classify a URL
def classify_url(url):
    text = extract_url_features(url)
    classification = model.predict([text])
    return classification[0]

# Read URLs from the input file
if not input_path.exists():
    raise FileNotFoundError(f"Input file not found at {input_path}.")
with open(input_path, "r") as f:
    urls = f.read().splitlines()

# Classify each URL and store results
classified_urls = []
for url in urls:
    if url.strip():  # Skip empty lines
        classification = classify_url(url)
        classified_urls.append({"url": url, "classification": classification})

# Save the classified URLs to the output JSON file
with open(output_path, "w") as f:
    json.dump(classified_urls, f, indent=4)

print(f"URLs classified and saved to {output_path}")