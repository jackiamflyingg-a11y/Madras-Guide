import json
import ollama
import os

# =========================
# 0. GLOBAL CACHE SETUP
# =========================
CACHE_FILE = "llm_cache.json"

try:
    with open(CACHE_FILE, "r", encoding="utf-8") as f:
        llm_response_cache = json.load(f)
except FileNotFoundError:
    llm_response_cache = {}

def save_cache():
    with open(CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(llm_response_cache, f, ensure_ascii=False, indent=2)

# =========================
# 1. LOAD KNOWLEDGE BASE
# =========================
def load_knowledge_base():
    with open("knowledge_base.json", "r", encoding="utf-8") as f:
        return json.load(f)

# =========================
# 2. RETRIEVE INFORMATION
# =========================
def retrieve_info(landmark_name):
    kb = load_knowledge_base()

    for key in kb:
        # Case-insensitive match
        if key.lower() == landmark_name.lower():
            return kb[key]

        # Alias support
        if "aliases" in kb[key]:
            if landmark_name.lower() in [a.lower() for a in kb[key]["aliases"]]:
                return kb[key]

    return None

# =========================
# 3. PROMPT BUILDER
# =========================
def build_prompt(landmark, objects, data):
    history = data.get("history", "Not available")
    architecture = data.get("architecture", "Not available")
    cultural_significance = data.get("cultural_significance", "Not available")
    fun_facts = data.get("fun_facts", "Not available")
    best_time = data.get("best_time", "Anytime")

    return f"""
You are an expert Chennai tourism guide.

Write a detailed, precise, and engaging paragraph (20 sentences) about the landmark,
as if guiding a tourist in person. Include historical, architectural, cultural, fun facts,
and advise visitors about the best time to visit. Ensure sentences are complete.

Landmark: {landmark}
Detected Objects: {', '.join(objects)}

Context:
History: {history}
Architecture: {architecture}
Cultural Significance: {cultural_significance}
Fun Facts: {fun_facts}
Best Time to Visit: {best_time}
"""

# =========================
# 4. LLM CALL
# =========================
def generate_response(prompt):
    print("Sending prompt to Mistral...")
    response = ollama.chat(
        model="mistral:7b-instruct-q4_0",
        messages=[{"role": "user", "content": prompt}],
        options={"num_predict": 600, "temperature": 0.2}
    )
    print("Response received!")
    return response["message"]["content"].strip().replace("\n"," ")

# =========================
# 5. RAG PIPELINE WITH CACHE
# =========================
def rag_pipeline(landmark, objects):
    key = landmark.lower()

    # ✅ Only use cache
    if key in llm_response_cache:
        print(f"Using cached LLM response for: {landmark}")
        return llm_response_cache[key]

    # ❌ Do NOT call LLM anymore
    print(f"No cached response for: {landmark}")
    return "Description not precomputed for this landmark."