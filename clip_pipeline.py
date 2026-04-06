import os
from PIL import Image
import torch
import clip
import io

# -------------------------------
# Device
# -------------------------------
device = "cpu"  # or "cuda" if available

# Load CLIP model
model, preprocess = clip.load("ViT-B/32", device=device)

# -------------------------------
# 1️⃣ Encode all images per landmark folder
# -------------------------------
def encode_images(image_folder="images", save_folder="embeddings"):
    """
    Encodes all images in subfolders of image_folder.
    Returns a dict:
        { landmark_name: tensor of shape (num_images, 512) }
    """
    landmark_embeddings = {}

    for landmark_name in os.listdir(image_folder):
        landmark_path = os.path.join(image_folder, landmark_name)
        if not os.path.isdir(landmark_path):
            continue  # skip files

        embeddings_list = []
        for file in os.listdir(landmark_path):
            if file.lower().endswith((".jpg", ".jpeg", ".png")):
                img_path = os.path.join(landmark_path, file)
                image = preprocess(Image.open(img_path).convert("RGB")).unsqueeze(0).to(device)

                with torch.no_grad():
                    emb = model.encode_image(image)
                    emb /= emb.norm(dim=-1, keepdim=True)
                    embeddings_list.append(emb.cpu())

        if embeddings_list:
            # Stack all embeddings for this landmark
            landmark_embeddings[landmark_name] = torch.vstack(embeddings_list)

    os.makedirs(save_folder, exist_ok=True)
    torch.save(landmark_embeddings, os.path.join(save_folder, "image_embeddings.pt"))

    return landmark_embeddings

# -------------------------------
# 2️⃣ Encode texts
# -------------------------------
def encode_texts(texts):
    text_tokens = clip.tokenize(texts).to(device)
    with torch.no_grad():
        text_embeddings = model.encode_text(text_tokens)
        text_embeddings /= text_embeddings.norm(dim=-1, keepdim=True)
    return text_embeddings.cpu()

# -------------------------------
# 3️⃣ Encode single image from bytes
# -------------------------------
def encode_single_image_bytes(image_bytes):
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    image = preprocess(image).unsqueeze(0).to(device)

    with torch.no_grad():
        emb = model.encode_image(image)
        emb /= emb.norm(dim=-1, keepdim=True)
    return emb.cpu()

# -------------------------------
# 4️⃣ Compute similarity
# -------------------------------
def compute_similarity(image_emb, landmark_embeddings):
    similarities = {}
    for name, emb in landmark_embeddings.items():
        sim = (image_emb @ emb.T).squeeze(0)
        similarities[name] = sim.max().item()  # max similarity across images
    return similarities

# -------------------------------
# 5️⃣ Test block
# -------------------------------
if __name__ == "__main__":
    embeddings_path = "embeddings/image_embeddings.pt"

    if os.path.exists(embeddings_path):
        print("Loading precomputed embeddings...")
        landmark_embeddings = torch.load(embeddings_path)
    else:
        print("Encoding all landmark images...")
        landmark_embeddings = encode_images(image_folder="images", save_folder="embeddings")
        print(f"Saved embeddings for {len(landmark_embeddings)} landmarks!")

    # Test with a single image
    test_image_path = "test.jpg"
    with open(test_image_path, "rb") as f:
        image_bytes = f.read()

    image_emb = encode_single_image_bytes(image_bytes)
    similarities = compute_similarity(image_emb, landmark_embeddings)
    top_matches = sorted(similarities.items(), key=lambda x: x[1], reverse=True)[:5]

    print("Top landmark matches:")
    for name, score in top_matches:
        print(f"{name}: {score:.4f}")