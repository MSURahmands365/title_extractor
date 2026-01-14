from preprocessor import extract_features
from extractors import build_extractive_title
from llm_service import TitleService

def run_pipeline(text_input: str):
    # Initialize Service
    service = TitleService()
    
    print("--- Starting Pipeline ---")
    
    # Step 1: Feature Extraction Using Spacy
    features = extract_features(text_input)
    
    # Step 2: Extractive Phase (Fast)
    extractive = build_extractive_title(features)
    print(f"Extractive Title: {extractive}")
    
    # Step 3: Abstractive Phase (LLM + Cache)
    # We pass the extractive title to the LLM for refinement
    final_title = service.get_abstractive_title(extractive)
    print(f"Final LLM Title: {final_title}")
    
    return final_title

if __name__ == "__main__":
  i='Y'
  for i in 'Y' or 'y':
    
    sample_text = "Seismic waves are energy waves that travel through the Earth..."
    user_input=("please enter your text")
    run_pipeline(user_input)
    i=input("if you wanna run again press Y:")