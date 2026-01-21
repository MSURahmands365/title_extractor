from title_pipeline.preprocessor import extract_features
from title_pipeline.extractors import build_extractive_title
from title_pipeline.llm_service import TitleService

def run_pipeline(text_input: str):

    service = TitleService()
    
    print("--- Starting Pipeline ---")
    
 
    features = extract_features(text_input)
    

    extractive = build_extractive_title(features)
    print(f"Extractive Title: {extractive}")
    
 
    final_title = service.get_abstractive_title(extractive,text_input)
    print(f"Final LLM Title: {final_title}")
    
    return final_title

if __name__ == "__main__":
    while True:
        user_input = input("\nEnter text to generate title (or 'exit' to quit): ")
        if user_input.lower() in ['exit', 'quit', 'n']:
            break
            

        final_title = run_pipeline(user_input)
        print(f"FINAL RESULT: {final_title}")