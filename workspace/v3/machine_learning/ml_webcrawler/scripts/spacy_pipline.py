import os
import spacy
import json
from spacy.training import Example
from spacy.tokens import DocBin

# Load SpaCy model
nlp = spacy.load("en_core_web_trf")

# Load training data from file
with open("v3/ml_webcrawler/data/spacy_training_data.json", "r") as f:
    TRAIN_DATA = json.load(f)

# Convert training data
examples = []
for text, annotations in TRAIN_DATA:
    doc = nlp.make_doc(text)
    example = Example.from_dict(doc, annotations)
    examples.append(example)

# Update model
optimizer = nlp.resume_training()
for i in range(10):  # Number of training iterations
    nlp.update(examples, drop=0.3, sgd=optimizer)

# Ensure full model directory path exists
import os
from pathlib import Path

# Create full path using proper Windows path separators
model_path = Path("v3/ml_webcrawler/models/spacy_model")
model_path.mkdir(parents=True, exist_ok=True)

# Verify directory was created
if not model_path.exists():
    raise RuntimeError(f"Failed to create model directory at {model_path}")

# Save model
nlp.to_disk(str(model_path))
