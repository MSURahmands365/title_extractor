import spacy

REDISURL = "redis://localhost:6379"
CACHEINDEX = "titles_cache_index"
LLMMODEL = "granite3.1-moe:latest"
EMBEDDINGMODEL = "all-MiniLM-L6-v2"
HIGH_VALUE_POS = {"NOUN", "PROPN", "ADJ"}
NLP_ENGINE = spacy.load('en_core_web_sm', disable=["textcat"])