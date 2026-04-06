import json
import logging
from pathlib import Path
from typing import Dict, Any
import pandas as pd
from pydantic import BaseModel, ValidationError
from sklearn.model_selection import train_test_split

class CrawledDataSchema(BaseModel):
    url: str
    html: str 
    text_content: str
    metadata: Dict[str, Any]
    classification_label: str = None

class DataPipeline:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.raw_data_path = Path("data/raw")
        self.processed_data_path = Path("data/processed")
        self._create_dirs()
        
    def _create_dirs(self):
        self.raw_data_path.mkdir(parents=True, exist_ok=True)
        self.processed_data_path.mkdir(parents=True, exist_ok=True)
        
    def validate_and_store_raw(self, data: Dict) -> bool:
        try:
            validated = CrawledDataSchema(**data)
            filename = f"{hash(validated.url)}.json"
            output_path = self.raw_data_path / filename
            
            with open(output_path, "w") as f:
                json.dump(validated.dict(), f)
                
            return True
        except ValidationError as e:
            self.logger.error(f"Data validation failed: {str(e)}")
            return False
            
    def process_to_training_data(self):
        raw_files = list(self.raw_data_path.glob("*.json"))
        if not raw_files:
            raise FileNotFoundError("No raw data files found")
            
        records = []
        for file in raw_files:
            with open(file) as f:
                data = json.load(f)
                records.append({
                    "text": data["text_content"],
                    "label": data["classification_label"],
                    "url": data["url"]
                })
                
        df = pd.DataFrame(records)
        train, test = train_test_split(df, test_size=0.2, random_state=42)
        
        train_path = self.processed_data_path / "train.parquet"
        test_path = self.processed_data_path / "test.parquet"
        
        train.to_parquet(train_path)
        test.to_parquet(test_path)
        
        return str(train_path), str(test_path)
