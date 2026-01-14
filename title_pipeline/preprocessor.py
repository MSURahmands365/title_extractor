import re, html
from itertools import islice
from collections import Counter
from .config import NLP_ENGINE, HIGH_VALUE_POS

URL_RE = re.compile(r"(?:http|https)://\S+|www\.\S+")
TAG_RE = re.compile(r"<[^>]+>")

def clean_text(text: str) -> str:
    if not isinstance(text, str): return ""
    text = html.unescape(text)
    text = URL_RE.sub(" ", text)
    text = TAG_RE.sub(" ", text)
    return re.sub(r"\s+", " ", text).strip()

def extract_features(text: str):
    raw_doc = NLP_ENGINE(text)
    cleaned = clean_text(text)
    clean_doc = NLP_ENGINE(cleaned) 

    anchors = [ent.text for ent in raw_doc.ents if ent.label_ in {"PERSON", "ORG", "GPE", "WORK_OF_ART"}]
    
    # Meaningful Tokens for Bigrams
    meaningful_tokens = [
        t.lemma_.lower() for t in clean_doc 
        if t.pos_ in HIGH_VALUE_POS and not t.is_stop and re.search(r"[A-Za-z]", t.text)
    ]
    
    bigrams = [" ".join(bg) for bg in zip(meaningful_tokens, islice(meaningful_tokens, 1, None))]

    return {
        "anchors": list(dict.fromkeys(anchors)),
        "ngrams": [b for b, _ in Counter(bigrams).most_common(10)],
        "keyphrases": [chunk.text.strip() for chunk in clean_doc.noun_chunks if len(chunk.text) > 2]
    }