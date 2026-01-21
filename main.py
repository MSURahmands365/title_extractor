from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, validator
from title_pipeline.preprocessor import extract_features
from title_pipeline.extractors import build_extractive_title
from title_pipeline.llm_service import TitleService

# 1. Define Request/Response Schemas
class TitleRequest(BaseModel):
    text: str=Field(
        min_length=30,
        max_length=4000,
        description="Input paragraph for title generation"
    )
    use_cache: bool = True
    @validator("text")
    def validate_text(cls, v):
        v = v.strip()
        if len(v.split()) < 5:
            raise ValueError("Text must contain at least 5 words")
        return v

class TitleResponse(BaseModel):
    extractive_title: str
    final_title: str
    processing_time: float

# 2. Initialize FastAPI and the Singleton Service
app = FastAPI(title="NLP Title Generation API")
title_service = TitleService()

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.post("/generate-title", response_model=TitleResponse)
async def generate_api_title(request: TitleRequest):
    import time
    start_time = time.perf_counter()

    try:
        features = extract_features(request.text)
        print(f" These Feature Extracted by Spacy NER Model {features}")
        extractive = build_extractive_title(features)
        print(f" this is role based title  {extractive}")
       
        # final = title_service.get_abstractive_title(extractive)
        final = title_service.get_abstractive_title(
          extractive,
          request.text,
          use_cache=request.use_cache
               )
        
        duration = time.perf_counter() - start_time
        
        return TitleResponse(
          extractive_title=extractive,
          final_title=final,
          processing_time=round(duration, 4)
                  )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)