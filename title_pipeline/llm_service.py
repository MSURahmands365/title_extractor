import re
import time
from langchain_community.chat_models import ChatOllama
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_redis import RedisSemanticCache
from langchain_core.prompts import PromptTemplate
from langchain_core.outputs import Generation
from .config import REDISURL, CACHEINDEX, LLMMODEL, EMBEDDINGMODEL
import inspect
class TitleService:
    def __init__(self): 
        self.embeddings = HuggingFaceEmbeddings(model_name=EMBEDDINGMODEL)
        self.llm = ChatOllama(model=LLMMODEL, temperature=0.3)
        self.cache = self._init_cache()
        
    def _init_cache(self):
     try:
        cache_params = {
            "redis_url": REDISURL,
            "embedding": self.embeddings,
            "embeddings": self.embeddings,
            "index_name": CACHEINDEX,
            "distance_threshold": 0.3
        }
        sig = inspect.signature(RedisSemanticCache.__init__)
        valid_params = {k: v for k, v in cache_params.items() if k in sig.parameters}
        
        return RedisSemanticCache(**valid_params)
     except Exception as e:
        print(f"Cache Offline: {e}")
        return None
    
    def get_abstractive_title(self, extractive_keywords: str, raw_input: str, use_cache:bool) :
        cache_key = raw_input.strip()
        start_time = time.perf_counter()

        if use_cache and self.cache:
            try:
                hits = self.cache.lookup(cache_key, "title_gen")
                if hits:
                    res = hits[0].text.strip()
                    print(f"\n--- [ SEMANTIC HIT ] ---\nTime: {time.perf_counter() - start_time:.4f}s")
                    return res
            except Exception as e:
                print(f"Lookup error: {e}")

        
        hybrid_context = f"KEYWORDS: {extractive_keywords}\nCONTEXT: {raw_input[:120]}..."

        template = """[ROLE]: Senior Technical Editor
    [TASK]: Synthesize the keywords and context into a 5-word title.
    [CONSTRAINTS]: 5 words exactly, Title Case, No punctuation.

    [DATA]:
    {text}

    [Refined 5-Word Title]:"""
        
        prompt = PromptTemplate.from_template(template)
        chain = prompt | self.llm.bind(stop=["\n"])

        response = chain.invoke({"text": hybrid_context})
        raw_output = (response.content or "").strip().replace('"', '')

    
        words = re.findall(r"[\w'-]+", raw_output)
        final_title = " ".join(words[:5]).title()

        
        if use_cache and self.cache:
            try:
                self.cache.update(cache_key, "title_gen", [Generation(text=final_title)])
            except Exception as e:
                print(f"Cache update failed: {e}")

        print(f"\n--- [ SEMANTIC MISS ] ---\nTime: {time.perf_counter() - start_time:.4f}s")
        return final_title

   