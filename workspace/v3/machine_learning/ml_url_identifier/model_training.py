import logging
from pathlib import Path
import pandas as pd
import spacy
from sklearn.svm import SVC
from sklearn.metrics import classification_report, confusion_matrix
from joblib import dump
import json

class ModelTrainer:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.nlp = spacy.load("en_core_web_md")
        self.model = SVC(kernel='linear', probability=True)
        self.vector_dim = self.nlp.vocab.vectors_length

    def load_data(self, train_path: str, test_path: str):
        self.train_df = pd.read_parquet(train_path)
        self.test_df = pd.read_parquet(test_path)
        self.logger.info(f"Loaded {len(self.train_df)} training and {len(self.test_df)} test samples")

    def vectorize(self, text: str) -> pd.Series:
        doc = self.nlp(text)
        return pd.Series(doc.vector)

    def prepare_features(self):
        # Vectorize text content
        self.X_train = self.train_df['text'].apply(self.vectorize)
        self.X_test = self.test_df['text'].apply(self.vectorize)
        self.y_train = self.train_df['label']
        self.y_test = self.test_df['label']

    def train(self):
        self.prepare_features()
        self.logger.info("Starting model training...")
        self.model.fit(self.X_train.tolist(), self.y_train)
        self.logger.info("Training completed")

    def evaluate(self):
        predictions = self.model.predict(self.X_test.tolist())
        report = classification_report(self.y_test, predictions, output_dict=True)
        cm = confusion_matrix(self.y_test, predictions)
        
        metrics = {
            'accuracy': report['accuracy'],
            'precision': report['weighted avg']['precision'],
            'recall': report['weighted avg']['recall'],
            'f1': report['weighted avg']['f1-score'],
            'confusion_matrix': cm.tolist()
        }
        return metrics

    def save_model(self, output_dir: str = "models"):
        model_dir = Path(output_dir)
        model_dir.mkdir(parents=True, exist_ok=True)
        
        model_path = model_dir / "page_classifier.joblib"
        config_path = model_dir / "model_config.json"
        
        dump(self.model, model_path)
        
        config = {
            "spacy_model": "en_core_web_md",
            "vector_dim": self.vector_dim,
            "class_labels": list(self.model.classes_)
        }
        
        with open(config_path, "w") as f:
            json.dump(config, f)
            
        return str(model_path), str(config_path)

def run_training_pipeline(train_data_path: str, test_data_path: str):
    trainer = ModelTrainer()
    trainer.load_data(train_data_path, test_data_path)
    trainer.train()
    metrics = trainer.evaluate()
    model_path, config_path = trainer.save_model()
    
    print(f"Model saved to {model_path}")
    print("Evaluation Metrics:")
    print(json.dumps(metrics, indent=2))
    
    return metrics

# Example usage:
if __name__ == "__main__":
    # First run the data pipeline
    from ml_webcrawler.data_pipeline import DataPipeline
    pipeline = DataPipeline()
    train_path, test_path = pipeline.process_to_training_data()
    
    # Then run the training
    run_training_pipeline(train_path, test_path)
