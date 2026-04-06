# precompute_llm.py
import json
import os
import sys

# Make sure Python can find your rag_utils.py and hybrid_match.py
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)

from rag_utils import rag_pipeline
from hybrid_match import landmark_structures

print(f"Running precompute in folder: {current_dir}")

# Store all precomputed LLM outputs
llm_cache = {}

for landmark in landmark_structures.keys():
    objects = list(landmark_structures[landmark])
    print(f"Processing landmark: {landmark}")
    llm_cache[landmark] = rag_pipeline(landmark, objects)

# Save to llm_cache.json in the same folder
cache_file = os.path.join(current_dir, "llm_cache.json")
with open(cache_file, "w", encoding="utf-8") as f:
    json.dump(llm_cache, f, indent=2, ensure_ascii=False)

print(f"Precomputed LLM cache saved to {cache_file} ✅")