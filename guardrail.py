import pandas as pd
import numpy as np
from pydantic import BaseModel, ValidationError, field_validator

# 1. Define the 'Gold Standard' Schema
class ReviewSchema(BaseModel):
    review_id: int
    text: str
    rating: int

    @field_validator('rating')
    def rating_must_be_valid(cls, v):
        if not (1 <= v <= 5):
            raise ValueError('Rating must be between 1 and 5')
        return v

# 2. The Quality Guardrail Class
class DataGuardrail:
    def __init__(self, df):
        self.df = df
        self.report = {"duplicates": 0, "schema_errors": 0, "valid_rows": 0}

    def run_checks(self):
        # Check for duplicates
        initial_len = len(self.df)
        self.df = self.df.drop_duplicates()
        self.report["duplicates"] = initial_len - len(self.df)

        # Validate rows against Schema
        valid_data = []
        for index, row in self.df.iterrows():
            try:
                valid_data.append(ReviewSchema(**row.to_dict()).model_dump())
            except ValidationError:
                self.report["schema_errors"] += 1
        
        self.report["valid_rows"] = len(valid_data)
        return pd.DataFrame(valid_data)

# 3. Simulation
if __name__ == "__main__":
    # Messy data simulation
    data = [
        {"review_id": 1, "text": "Great!", "rating": 5},
        {"review_id": 1, "text": "Great!", "rating": 5}, # Duplicate
        {"review_id": 2, "text": "Bad", "rating": 10},   # Invalid Rating
    ]
    df = pd.DataFrame(data)
    
    guard = DataGuardrail(df)
    clean_df = guard.run_checks()
    
    print("--- DATA QUALITY REPORT ---")
    print(guard.report)
