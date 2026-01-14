# import time
# from langchain_community.chat_models import ChatOllama
# from langchain_huggingface import HuggingFaceEmbeddings
# from langchain_redis import RedisSemanticCache
# from langchain_core.prompts import PromptTemplate
# from langchain_core.outputs import Generation
# from .config import REDIS_URL, CACHE_INDEX, LLM_MODEL, EMBEDDING_MODEL

# class TitleService:
#     def __init__(self):
#         self.embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)
#         self.llm = ChatOllama(model=LLM_MODEL, temperature=0.3)
#         self.cache = self._init_cache()
        
#     def _init_cache(self):
#         # Professional fallback logic for Cache
#         try:
#             return RedisSemanticCache(
#                 redis_url=REDIS_URL, 
#                 embedding=self.embeddings,
#                 index_name=CACHE_INDEX,
#                 distance_threshold=0.1
#             )
#         except Exception as e:
#             print(f"Cache Offline: {e}")
#             return None

#     def get_abstractive_title(self, context_text: str) -> str:
#         # 1. Cache Lookup
#         if self.cache:
#             hits = self.cache.lookup(context_text, "title_gen")
#             if hits: return hits[0].text

#         # 2. LLM Generation
#         template = "Create a professional 5-word title for: {text}\nTitle:"
#         prompt = PromptTemplate.from_template(template)
#         chain = prompt | self.llm.bind(stop=["\n"])
        
#         response = chain.invoke({"text": context_text})
#         final_title = response.content.strip().title()

#         # 3. Update Cache
#         if self.cache:
#             self.cache.update(context_text, "title_gen", [Generation(text=final_title)])
            
#         return final_title

import re
import time
from langchain_community.chat_models import ChatOllama
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_redis import RedisSemanticCache
from langchain_core.prompts import PromptTemplate
from langchain_core.outputs import Generation
from .config import REDIS_URL, CACHE_INDEX, LLM_MODEL, EMBEDDING_MODEL

class TitleService:
    def __init__(self): 
        self.embeddings = HuggingFaceEmbeddings(model_name=EMBEDDINGMODEL)
        self.llm = ChatOllama(model=LLMMODEL, temperature=0.3)
        self.cache = self._init_cache()
        
    def _init_cache(self):
        # Professional fallback logic for Cache
        try:
            return RedisSemanticCache(
                redis_url=REDIS_URL,
                embedding=self.embeddings,
                index_name=CACHE_INDEX,
                distance_threshold=0.1
            )
        except Exception as e:
            print(f"Cache Offline: {e}")
            return None

    def get_abstractive_title(self, context_text: str) -> str:
        # 0. Prepare input (match notebook behavior)
        cleaned = (context_text or "").strip()
        start_time = time.perf_counter()

        # 1. Cache Lookup (with try/except like notebook)
        if self.cache:
            try:
                hits = self.cache.lookup(cleaned, "title_gen")
                if hits:
                    res = hits[0].text.strip()
                    if res:
                        # Return cached value directly (notebook returns cached as-is)
                        # Optionally could clamp here too, but notebook returns as stored
                        print(f"\n--- [ SEMANTIC HIT ] ---\nTime: {time.perf_counter() - start_time:.4f}s")
                        return res
            except Exception as e:
                print(f"Lookup error: {e}")

        # 2. LLM Generation (use notebook prompt + stop tokens)
        template = """[ROLE]: Professional Topic Assigner
[TASK]:Understand and Convert the provided Extractive Input into a refined Abstractive Title.
[CONSTRAINTS]: 
- Length: Exactly 5 words.
- Format: Title Case.
- Tone: Formal and Scholarly. 
- Content: Focus on the core technical concept.
Input: {text}
Title:"""
        prompt = PromptTemplate.from_template(template)
        chain = prompt | self.llm.bind(stop=["\n", "Input:"])

        response = chain.invoke({"text": cleaned})
        raw_output = (response.content or "").strip().replace('"', '')

        # 3. HARD 5-WORD RULE (same regex and logic as notebook)
        words = re.findall(r"[\w'-]+", raw_output)
        final_title = " ".join(words[:5]).title()

        # Fallback if LLM output was empty/weird
        if not final_title or len(final_title) < 2:
            final_title = "New Conversation"

        # 4. Update Cache (with try/except like notebook)
        if self.cache:
            try:
                self.cache.update(cleaned, "title_gen", [Generation(text=final_title)])
            except Exception as e:
                print(f"Cache update failed: {e}")

        print(f"\n--- [ SEMANTIC MISS ] ---\nTime: {time.perf_counter() - start_time:.4f}s")
        # Optional: print the generated title for traceability like notebook
        print(f"Generated: {final_title}")
        return final_title
