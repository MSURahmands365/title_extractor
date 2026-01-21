import os
import re
import html
import spacy
from langchain_ollama import OllamaLLM
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_redis import RedisSemanticCache
from langchain_core.globals import set_llm_cache
from langchain_core.prompts import PromptTemplate

# --- 1. SETUP & PREPROCESSING (Your core logic) ---
nlp = spacy.load("en_core_web_sm", disable=["ner", "parser", "textcat"])

def cleantextpreservewords(text: str) -> str:
    """Your original cleaning logic."""
    if not isinstance(text, str): return ""
    text = html.unescape(text)
    text = re.sub(r"(?:http|https)://\S+|www.\S+", " ", text)
    text = re.sub(r"<[^>]+>", " ", text)
    return " ".join(text.split())

import spacy

nlp = spacy.load("en_core_web_sm")

def extract_intent_signature(text: str):
    doc = nlp(text)
    action = ""
    obj = ""
    context_tags = []

    for token in doc:
        # 1. Extract Action (The Root Verb)
        if token.dep_ == "ROOT":
            action = token.lemma_.lower()
        
        # 2. Extract Object (Direct or Prepositional Object of the Action)
        if token.dep_ in ("dobj", "pobj") and token.head.dep_ == "ROOT":
            obj = token.lemma_.lower()

        # 3. Extract Context (Named Entities like ORG or PRODUCT)
        if token.ent_type_ in ("ORG", "PRODUCT", "GPE"):
            context_tags.append(token.text.lower())

    # Create a stable string key for the cache
    # Format: action:object|context
    signature = f"{action}:{obj}"
    if context_tags:
        signature += f"|{','.join(sorted(set(context_tags)))}"
    
    return signature


embedding = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

# Ollama Fallback
llm = OllamaLLM(model="granite3.1-moe:latest")

# Redis Semantic Cache (Production Grade)
# distance_threshold: 0.2 means meanings must be very close to match.
set_llm_cache(RedisSemanticCache(
    redis_url="redis://localhost:6379",
    embeddings=embedding,
    distance_threshold=0.2 
))

# --- 3. THE FINAL ENGINE ---
def generate_conversation_title(user_input: str) -> str:
    # A. Clean text using your function
    cleaned = cleantextpreservewords(user_input)
    
    if len(cleaned) < 5:
        return "New Chat"

    # B. Define the professional prompt
    template = """
    Summarize the user request into a professional 3-word title.
    User Request: {text}
    Title:"""
    
    prompt = PromptTemplate.from_template(template)
    chain = prompt | llm
    
    # C. EXECUTE: LangChain + Redis handles the semantic search automatically.
    # If "Reset password" is in cache, "Change login" will HIT the cache.
    response = chain.invoke({"text": cleaned})
    
    return response.strip().replace('"', '')

# --- TEST ---
if __name__ == "__main__":
    print("Result:", generate_conversation_title("I'm locked out of my email and need to reset my password"))