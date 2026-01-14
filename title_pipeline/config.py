import spacy

REDIS_URL = "redis://localhost:6379"
CACHE_INDEX = "titles_cache_index"
LLM_MODEL = "granite3.1-moe:latest"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# NLP Constants
HIGH_VALUE_POS = {"NOUN", "PROPN", "ADJ"}
NLP_ENGINE = spacy.load('en_core_web_sm', disable=["textcat"])