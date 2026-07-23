
# ============================================================
# register.py
# PURPOSE: Register a student's face into our system
# 
# FLOW:
# Student gives (name + roll number + photo)
#         ↓
# We detect their face in the photo
#         ↓
# We convert face → 128 numbers (embedding)
#         ↓
# We save [name, roll_no, embedding] to database
# ============================================================

import os

# Silence TensorFlow noise
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'

import json
import numpy as np

from utils import load_database, save_database
from deepface import DeepFace

# ============================================================
# WHY JSON?
# We need to save face data permanently on disk
# JSON is like a simple text-based database
# It stores data like a Python dictionary
# Easy to read, easy to write, no extra setup needed
#
# Our database will look like this:
# {
#   "students": [
#     {
#       "name": "John Doe",
#       "roll_no": "101",
#       "embedding": [0.4, -0.2, 0.8, ...]
#     },
#     ...
#   ]
# }
# ============================================================














# ============================================================
# MAIN FUNCTION
# ============================================================

def register_student(name, roll_no, image_paths):
    # --------------------------------------------------------
    # PURPOSE: Register ONE student using MULTIPLE photos
    #
    # PARAMETERS:
    # name        → student's full name (string)
    # roll_no     → student's roll number (string)
    # image_paths → LIST of photo paths (list of strings)
    #
    # WHY MULTIPLE PHOTOS?
    # --------------------------------------------------------
    # 1 photo only:
    # → stores ONE angle, ONE lighting
    # → class photo from different angle → NO MATCH ❌
    #
    # Multiple photos:
    # → stores AVERAGE of all angles
    # → class photo from any angle → MATCH ✅
    # --------------------------------------------------------

    print(f"\n📸 Registering {name} (Roll No: {roll_no})...")
    print(f"   Photos provided: {len(image_paths)}")

    # --------------------------------------------------------
    # STEP 1 — Load existing database
    # --------------------------------------------------------
    data = load_database()

    # --------------------------------------------------------
    # STEP 2 — Check if already registered
    # --------------------------------------------------------
    for student in data["students"]:
        if student["roll_no"] == roll_no:
            print(f"⚠️  Roll No {roll_no} already registered!")
            print(f"   Delete database.json and re-register to update")
            return

    # --------------------------------------------------------
    # STEP 3 — Generate embeddings from ALL photos
    # --------------------------------------------------------
    all_embeddings = []  # store embeddings from each photo

    for i, image_path in enumerate(image_paths):
        print(f"\n   Processing photo {i+1}/{len(image_paths)}: {image_path}")

        # Check if photo exists
        if not os.path.exists(image_path):
            print(f"   ⚠️  Photo not found: {image_path} — skipping")
            continue

        try:
            result = DeepFace.represent(
                img_path=image_path,
                model_name="Facenet",
                detector_backend="opencv",
                enforce_detection=False,
                align=True
            )

            embedding  = result[0]['embedding']
            confidence = result[0]['face_confidence']

            # # Skip low confidence photos
            # if confidence < 0.7:
            #     print(f"   ⚠️  Low confidence ({confidence:.2f}) — skipping this photo")
            #     continue

            all_embeddings.append(embedding)
            print(f"   ✅ Photo {i+1} processed (confidence: {confidence:.2f})")

        except Exception as e:
            print(f"   ❌ Error processing photo {i+1}: {e}")
            continue

    # --------------------------------------------------------
    # STEP 4 — Check if we got enough valid embeddings
    # --------------------------------------------------------
    if len(all_embeddings) == 0:
        print(f"\n❌ No valid photos found for {name}! Registration failed.")
        return

    print(f"\n   ✅ Successfully processed {len(all_embeddings)}/{len(image_paths)} photos")

    # --------------------------------------------------------
    # STEP 5 — Calculate AVERAGE embedding
    # --------------------------------------------------------
    # WHY AVERAGE?
    # Photo 1 → [0.4, -0.2, 0.8...]
    # Photo 2 → [0.3, -0.1, 0.9...]
    # Photo 3 → [0.5, -0.3, 0.7...]
    #                 ↓
    # Average → [0.4, -0.2, 0.8...]
    # Represents ALL angles in ONE embedding! ✅
    # --------------------------------------------------------
    avg_embedding = np.mean(all_embeddings, axis=0).tolist()

    # --------------------------------------------------------
    # STEP 6 — Save to database
    # --------------------------------------------------------
    student_data = {
        "name"          : name,
        "roll_no"       : roll_no,
        "embedding"     : avg_embedding,
        "photos_used"   : len(all_embeddings)  # how many photos used
    }

    data["students"].append(student_data)
    save_database(data)

    print(f"\n✅ {name} registered successfully!")
    print(f"   Photos used    : {len(all_embeddings)}")
    print(f"   Embedding size : {len(avg_embedding)} numbers")
    print(f"   Total students : {len(data['students'])}")















# ============================================================
# REGISTER YOUR STUDENTS HERE
# Add as many photos as possible per student!
# ============================================================

if __name__ == "__main__":

    # ✅ Student 1
    register_student(
        name        = "rdj",
        roll_no     = "102",
        image_paths = [
            "dataset/rdj-1.jpg",
            "dataset/rdj-2.jpg",
            "dataset/rdj-3.jpg",
        ]
    )

    # ✅ Student 2
    register_student(
        name        = "Garry",
        roll_no     = "101",
        image_paths = [
            "dataset/garry-1.jpg",
            "dataset/garry-2.jpg",
        ]
    )

    # ✅ Student 3
    register_student(
        name        = "jack",
        roll_no     = "103",
        image_paths = [
            "dataset/jack-1.jpg",
            "dataset/jack-2.jpg",
        ]
    )

    # Final count
    data = load_database()
    print(f"\n📊 Database now has {len(data['students'])} students registered.")