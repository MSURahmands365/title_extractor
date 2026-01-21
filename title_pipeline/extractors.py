import re

def build_extractive_title(pre_data: dict, max_words: int = 20) -> str:
    """
    Fixed for Demo: Maintains word integrity and prevents token merging.
    """
    if not pre_data or not isinstance(pre_data, dict):
        return "New Chat"

    components = []

  
    if pre_data.get("anchors"):
      
        anchors = [str(a).strip() for a in pre_data["anchors"] if len(str(a)) > 1]
        components.extend(anchors[:3])


    if pre_data.get("ngrams"):
        added = 0
        current_text_block = " ".join(components).lower()
        for gram in pre_data["ngrams"]:
            if added >= 4: break 
            

            clean_gram = str(gram).strip()
            

            if not any(word in current_text_block for word in clean_gram.lower().split()):
                components.append(clean_gram)
                added += 1
    

    if len(components) < 2 and pre_data.get("keyphrases"):
        components.extend([p.strip() for p in pre_data["keyphrases"][:2]])

    if not components:
        return "New Chat"

    candidate = " ".join(components)
    
    
    candidate = re.sub(r"[^a-zA-Z0-9\s\-]", " ", candidate)
    

    words = candidate.split()
    seen = set()
    unique_words = []
    for w in words:
        if w.lower() not in seen:
            unique_words.append(w)
            seen.add(w.lower())
    
  
    final_extractive = " ".join(unique_words[:max_words]).title()
    return final_extractive.strip()