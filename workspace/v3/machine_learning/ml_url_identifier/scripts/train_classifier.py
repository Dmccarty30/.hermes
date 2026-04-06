# Script 2: train_classifier.py
import json
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.pipeline import Pipeline
from joblib import dump

# Load processed training data
with open(r"v3\machine_learning\ml_url_identifier\data\processed_training_data.json", "r") as f:
    training_data = json.load(f)

# Prepare texts and labels
texts = [item["text"] for item in training_data]
labels = [item["label"] for item in training_data]

# Train the model
pipeline = Pipeline([
    ("tfidf", TfidfVectorizer(max_features=5000)),
    ("classifier", LinearSVC())
])
pipeline.fit(texts, labels)

# Ensure full model directory path exists
import os
from pathlib import Path

# Create full path using proper Windows path separators
model_path = Path("v3/ml_webcrawler/models/nlp_model")
model_path.mkdir(parents=True, exist_ok=True)

# Verify directory was created
if not model_path.exists():
    raise RuntimeError(f"Failed to create model directory at {model_path}")

# Save model
dump(pipeline, str(model_path / 'url_classifier.joblib'))
