import json
import os
from clip_pipeline import encode_single_image_bytes, compute_similarity, encode_images
from yolo import yolo_detect
from rag_utils import rag_pipeline  # now includes caching

# ---------------- Helper ----------------
def clean_landmark_name(filename):
    """Remove file extension and underscores, keep full landmark name"""
    name = os.path.splitext(filename)[0]
    name = name.replace("_", " ")
    return name.strip()

# ---------------- Load Embeddings & Landmarks ----------------
image_embeddings = encode_images(image_folder="images")

with open("chennai_landmarks.json", "r", encoding="utf-8") as f:
    landmarks_json = json.load(f)

landmarks = [l for l in landmarks_json if l.get("name")]

# ---------------- Landmark structures ----------------
landmark_structures = {
    "All India Radio": {"building", "tower"},
    "Anna Centenary": {"memorial", "building"},
    "Anna Memorial": {"memorial"},
    "Anna Nagar Tower": {"tower"},
    "Annai Velankanni Church": {"church", "tower"},
    "Armenian Church": {"church", "tower"},
    "AVM Studios": {"building"},
    "Besant Nagar Beach": {"beach", "person"},
    "Birla Planetorium": {"building"},
    "Chennai Engineering College": {"building"},
    "DakshinaChitra Heritage Museum": {"building", "person"},
    "EA Thousand Light": {"building", "person"},
    "Egmore Railway Station": {"building", "train"},
    "Fort St. George": {"building", "clock", "person"},
    "Freemasons Hall": {"building"},
    "Gemini Flyover": {"bridge"},
    "Government Museum and National Art Gallery": {"building"},
    "Higginbothams": {"building"},
    "IIT Chennai": {"building"},
    "Jayalalitha Memorial": {"memorial"},
    "Kalaignar Memorial": {"memorial"},
    "Kapaleeshwarar Temple": {"tower", "person"},
    "Kathipara Flyover": {"bridge", "vehicle"},
    "Labour Statue": {"statue", "person"},
    "LIC Building": {"building"},
    "M A Chidambaram Stadium": {"stadium", "person"},
    "Madras Christian College": {"building"},
    "Madras Cricket Club": {"building"},
    "Madras High Court": {"building"},
    "Madras Medical College": {"building"},
    "Madras War Cemetery": {"person", "bench", "tree"},
    "Mahatma Gandhi Statue": {"statue", "person"},
    "Marina Beach": {"beach", "person"},
    "MGR Central Railway Station": {"building", "train"},
    "MGR Memorial": {"memorial"},
    "Mint Street": {"street", "person"},
    "Napier Bridge": {"bridge"},
    "Nettykuppam pier": {"pier"},
    "Pallavaram Hill": {"hill"},
    "Presidency College": {"building"},
    "Rajiv Gandhi Hospital": {"building"},
    "Ranganathan Street": {"street", "person"},
    "Ripon Building": {"building", "clock"},
    "Royapuram Railway Station": {"building", "train"},
    "San Thome Cathedral Basilica": {"church", "tower"},
    "Secretariat Park": {"park", "tree"},
    "Semmozhi Poonga": {"park", "tree"},
    "Spencer Plaza": {"building"},
    "St George Anglo Indian School": {"building"},
    "St Thomas Mount Church": {"church", "tower"},
    "Thousand Light Mosque": {"mosque", "tower"},
    "University of Madras": {"building"},
    "Valluvar Kottam": {"building", "person"},
    "Victory War Memorial": {"memorial"},
    "Vivekananda House": {"building", "person"},
    "VR Mall": {"building"}
}

# ---------------- Hybrid Matching Pipeline ----------------
def hybrid_match_pipeline(image_bytes):
    # ---- CLIP Similarity Calculation ----
    query_embedding = encode_single_image_bytes(image_bytes)
    clip_scores = compute_similarity(query_embedding, image_embeddings)

    # ---- YOLO Detection ----
    detected_objects = yolo_detect(image_bytes)
    detected_labels = [obj["label"] for obj in detected_objects]

    # ---- Only CLIP decides final scores ----
    final_scores = clip_scores

    # Select best match
    best_match_file = max(final_scores, key=final_scores.get)
    best_match = clean_landmark_name(best_match_file)

    # ---- RAG description (with caching) ----
    rag_description = rag_pipeline(best_match, detected_labels)

    # ---- Debug ----
    print(f"Best match file: '{best_match_file}'")
    print(f"Cleaned landmark name: '{best_match}'")
    print(f"YOLO detected objects: {detected_labels}")

    return {
        "clip_scores": clip_scores,
        "yolo_objects": detected_labels,
        "final_scores": final_scores,
        "best_match": best_match,
        "best_match_file": best_match_file,
        "rag_description": rag_description
    }

# ---------------- Example Usage ----------------
if __name__ == "__main__":
    with open("test.jpg", "rb") as f:
        image_bytes = f.read()

    result = hybrid_match_pipeline(image_bytes)
    print("\nFinal Prediction:", result["best_match"])
    print("\nRAG Description:", result["rag_description"])