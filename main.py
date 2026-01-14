from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from title_pipeline.preprocessor import extract_features
from title_pipeline.extractors import build_extractive_title
from title_pipeline.llm_service import TitleService

# 1. Define Request/Response Schemas
class TitleRequest(BaseModel):
    text: str
    use_cache: bool = True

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
    
    if not request.text.strip():
        raise HTTPException(status_code=400, detail="Text input is empty")

    try:
        # Step 1: NLP Extraction
        features = extract_features(request.text)
        
        # Step 2: Extractive Phase
        extractive = build_extractive_title(features)
        
        # Step 3: Abstractive Phase (LLM)
        # Passing 'extractive' to the LLM as a condensed summary
        final = title_service.get_abstractive_title(extractive)
        
        duration = time.perf_counter() - start_time
        
        return {
            "extractive_title": extractive,
            "final_title": final,
            "processing_time": round(duration, 4)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)