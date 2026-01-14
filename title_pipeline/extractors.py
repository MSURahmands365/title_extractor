# import re

# def build_extractive_title(pre_data: dict, max_words: int = 8) -> str:
#     components = []
#     if pre_data.get("anchors"):
#         components.extend(pre_data["anchors"][:2])
    
#     if pre_data.get("ngrams"):
#         for gram in pre_data["ngrams"][:2]:
#             if gram.lower() not in [c.lower() for c in components]:
#                 components.append(gram)
    
#     candidate = " ".join(components)
#     candidate = re.sub(r"[^\w\s'\-]", "", candidate)
#     words = candidate.split()
    
#     seen = set()
#     unique_words = [w for w in words if not (w.lower() in seen or seen.add(w.lower()))]
#     return " ".join(unique_words[:max_words]).title() or "New Chat"
import re

def build_extractive_title(pre_data: dict, max_words: int = 15) -> str:
    """
    Balanced Extractive Title: Ensures Context (N-grams) is not 
    crowded out by Entities (Anchors).
    """
    if not pre_data or not isinstance(pre_data, dict):
        return "New Chat"

    components = []

    # 1. Subject (Anchors) - Limit to 1-2 to save space for context
    if pre_data.get("anchors"):
        anchors = list(dict.fromkeys(pre_data["anchors"]))[:2]
        components.extend(anchors)

    # 2. Context (The "Juice") - Force at least 3-4 top ngrams
    # This is where 'hotspot coffee' and 'coffee lovers' live
    if pre_data.get("ngrams"):
        added = 0
        for gram in pre_data["ngrams"]:
            if added >= 4: break # Allow more context
            # Avoid adding something like "Islamabad" again if it's in an anchor
            if not any(word in " ".join(components).lower() for word in gram.lower().split()):
                components.append(gram)
                added += 1
    
    # 3. Fallback to Keyphrases only if we are still 'thin'
    if len(components) < 3 and pre_data.get("keyphrases"):
        components.extend(pre_data["keyphrases"][:2])

    if not components:
        return "New Chat"

    # Join components and clean
    candidate = " ".join(components)
    candidate = re.sub(r"[^\w\s'\-]", "", candidate)
    
    # Deduplicate words while preserving order
    words = candidate.split()
    seen = set()
    unique_words = [w for w in words if not (w.lower() in seen or seen.add(w.lower()))]
    
   
    title = " ".join(unique_words[:max_words]).title()

    return title if title else "New Chat"
