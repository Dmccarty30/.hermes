from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from urllib.parse import urlsplit
from joblib import dump
import json
from pathlib import Path
import numpy as np

# Function to extract features from a URL
def extract_url_features(url):
    parsed_url = urlsplit(url)
    path_query = f"{parsed_url.path}{parsed_url.query}"
    return path_query

# Load training data
def load_training_data():
    # TODO: Replace with actual training data path
    data_path = Path("v3/machine_learning/ml_url_identifier/data/training_data.json")
    with open(data_path) as f:
        data = json.load(f)
    
    urls = []
    labels = []
    for item in data:
        urls.append(extract_url_features(item['url']))
        labels.append(item['label'])
    
    return np.array(urls), np.array(labels)

# Create and train the model
def train_model():
    # Load training data
    X, y = load_training_data()
    
    # Split data into training and validation sets
    X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Create model pipeline
    model = Pipeline([
        ('tfidf', TfidfVectorizer()),
        ('clf', LogisticRegression())
    ])
    
    # Train the model
    model.fit(X_train, y_train)
    
    # Evaluate on validation set
    val_score = model.score(X_val, y_val)
    print(f"Validation accuracy: {val_score:.2f}")
    
    return model

if __name__ == "__main__":
    # Train the model
    model = train_model()
    
    # Save the model
    model_path = Path("v3/machine_learning/ml_url_identifier/models/url_classifier.joblib")
    model_path.parent.mkdir(parents=True, exist_ok=True)
    dump(model, model_path)
    print(f"Model saved to {model_path}")
