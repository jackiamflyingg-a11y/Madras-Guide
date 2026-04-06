from rag_utils import rag_pipeline
from hybrid_match import hybrid_match_pipeline

# 1️⃣ Read image as bytes
with open("test.jpg", "rb") as f:
    image_bytes = f.read()

# 2️⃣ Run hybrid pipeline (CLIP + YOLO + boosting)
hybrid_output = hybrid_match_pipeline(image_bytes)

# 3️⃣ Run RAG pipeline using hybrid output
rag_description = rag_pipeline(
    landmark=hybrid_output["best_match"],
    objects=hybrid_output["yolo_objects"]
)

# 4️⃣ Print results
print("Detected Objects:", hybrid_output["yolo_objects"])
print("Best Landmark Match:", hybrid_output["best_match"])
print("RAG Description:\n", rag_description)