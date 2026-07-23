#=============================================================
# 1. Take class photos as input
# 2. Detect all faces in each photo
# 3. Generate encoding for each detected face
# 4. Compare each encoding with database encodings
# 5. Match found? → mark PRESENT
#    No match?   → mark ABSENT
# 6. Output CSV with attendance
#=============================================================


# ============================================================
# recognize.py
# PURPOSE: Recognize faces in class photo and mark attendance
#
# FLOW:
# Take class photos
#         ↓
# Detect all faces in each photo
#         ↓
# Generate encoding for each face
#         ↓
# Compare with database encodings
#         ↓
# Match found? → mark PRESENT
# No match?   → mark ABSENT
#         ↓
# Export attendance CSV
# ============================================================

import os
import json
import csv
from datetime import datetime
import numpy as np

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'

from deepface import DeepFace
from utils import load_database, save_database

#-----------------------------------------------------------
# How similar two faces need to be to count as a match
# Lower = stricter, Higher = more lenient
#-----------------------------------------------------------
THRESHOLD = 10












#---------------------------------------------------------------------------
# Recognition phase (recognize.py):
# Class photo → detect all faces → for each face:
#                                         ↓
#                                get_face_embedding()  ← THIS FUNCTION
#                                         ↓
#                                [128 numbers of unknown face]
#                                         ↓
#                                compare with database numbers
#                                         ↓
#                                match? → PRESENT ✅
#---------------------------------------------------------------------------
def get_face_embedding(image_path):
    # --------------------------------------------------------
    # PURPOSE: Extract embedding from a single face image
    #
    # This is different from registration!
    # Here we're getting embedding of a face CROPPED from
    # the class photo — not a full student photo
    # --------------------------------------------------------
    try:
        result = DeepFace.represent(
            img_path=image_path,
            model_name="Facenet",
            detector_backend="opencv",
            enforce_detection=False,
            align=True
        )
        return result[0]['embedding']
    
    except Exception as e:
        print(f"❌ Error getting embedding: {e}")
        #--------------------------------------------
        # Without None -> (programm crashes):
        #     35 faces in photo
        #     Face 3 fails → CRASH 💀
        #     Faces 4-35 → never processed ❌
        #     Start all over again 😭
        #
        #     With None (graceful):
        #     35 faces in photo
        #     Face 3 fails → returns None → SKIP 
        #     Faces 4-35 → still processed ✅
        #     Attendance continues normally 😄
        #--------------------------------------------
        return None
    
    
    
    
    
    
    
    
    
    
    
    
    
    
def compare_faces(unknown_embedding, database):
    # --------------------------------------------------------
    # PURPOSE: Compare an unknown face with all students
    #          in database and find the best match
    #
    # PARAMETERS:
    # unknown_embedding → 128 numbers of face from class photo
    # database          → all registered students
    #
    # RETURNS:
    # best matching student's name + roll_no
    # OR None if no match found
    #
    # HOW IT WORKS:
    # Unknown face    → [0.4, -0.2, 0.8, 0.1...]
    # John's face     → [0.4, -0.2, 0.7, 0.1...]  distance = 0.21 ✅
    # Jane's face     → [0.9,  0.5, 0.1, 0.8...]  distance = 0.87 ❌
    # 
    # Lowest distance = best match!
    # --------------------------------------------------------

    best_match = None
    best_distance = float('inf')  # start with infinity

    # Convert unknown embedding to numpy array for math operations
    unknown_emb = np.array(unknown_embedding)

    # Loop through every student in database
    for student in database["students"]:

        # Convert stored embedding to numpy array
        stored_emb = np.array(student["embedding"])

        # Calculate distance between two embeddings
        # --------------------------------------------------------
        # np.linalg.norm = Euclidean distance formula
        # measures how different two sets of numbers are
        # Small distance = similar faces
        # Large distance = different faces
        #
        # It's Euclidean distance 🧠
        # Think of 2 points on a map:
        # Point A = (3, 4)
        # Point B = (6, 8)
        #         ↓
        # Distance = √((6-3)² + (8-4)²) = 5
        # Same concept but with 128 numbers instead of 2!
        # --------------------------------------------------------
        distance = np.linalg.norm(unknown_emb - stored_emb)

        # Is this the closest match so far?
        if distance < best_distance:
            best_distance = distance
            best_match = student

    # --------------------------------------------------------
    # Check if best match is close enough to count as a match
    # If distance > THRESHOLD → no reliable match found
    # --------------------------------------------------------
    if best_distance < THRESHOLD:
        print(f"✅ Match found: {best_match['name']} (distance: {best_distance:.2f})")
        return best_match
    else:
        print(f"❓ Unknown face (distance: {best_distance:.2f})")
        return None














def process_class_photo(image_path, database):
    # --------------------------------------------------------
    # PURPOSE: Process ONE class photo
    #          Detect all faces and identify each one
    #
    # PARAMETERS:
    # image_path → path to class photo
    # database   → all registered students
    #
    # RETURNS:
    # set of recognized student roll numbers
    #
    # WHY SET?
    # Set automatically removes duplicates!
    # Same student appearing twice → counted once only ✅
    # --------------------------------------------------------

    print(f"\n📸 Processing photo: {image_path}")
    recognized = set()  # stores roll numbers of recognized students

    try:
        # STEP 1 — Detect ALL faces in the class photo
        # --------------------------------------------------------
        # extract_faces() scans entire photo
        # returns list of all faces found
        # --------------------------------------------------------
        faces = DeepFace.extract_faces(
            img_path=image_path,
            detector_backend="opencv",
            enforce_detection=False,
            align=True
        )

        print(f"   Found {len(faces)} faces in photo")

        # STEP 2 — Process each face one by one
        for i, face in enumerate(faces):
            print(f"   Processing face {i+1}/{len(faces)}...")

            # Skip if confidence is too low
            # blurry or partial faces
            if face['confidence'] < 0.7:
                print(f"   ⚠️ Face {i+1} confidence too low, skipping...")
                continue

            # STEP 3 — Get the face image from result
            # face['face'] contains the cropped face image
            # as a numpy array
            face_image = face['face']

            # STEP 4 — Generate embedding for this face
            try:
                result = DeepFace.represent(
                    img_path=face_image,
                    model_name="Facenet",
                    detector_backend="skip",  # already detected!
                    #----------------------------------------------------------------------------
                    # Normal flow:
                    # image → DETECT face → ENCODE face
                    #
                    # Our flow:
                    # class photo → DeepFace.extract_faces() → already detected! ✅
                    #                                                 ↓
                    #                                         face_image (cropped)
                    #                                                 ↓
                    #                                     DeepFace.represent()
                    #                                     detector_backend="skip"
                    #                                     → SKIP detection (already done!)
                    #                                     → just ENCODE directly ✅
                    #----------------------------------------------------------------------------
                    enforce_detection=False,
                    align=True
                )
                embedding = result[0]['embedding']

            except Exception as e:
                print(f"   ❌ Could not get embedding for face {i+1}: {e}")
                continue

            # STEP 5 — Compare with database
            match = compare_faces(embedding, database)

            # STEP 6 — If match found, add to recognized set
            if match:
                recognized.add(match['roll_no'])

    except Exception as e:
        print(f"❌ Error processing photo: {e}")

    return recognized














def take_attendance(photo_paths):
    # --------------------------------------------------------
    # PURPOSE: Process multiple class photos and generate
    #          attendance CSV
    #
    # PARAMETERS:
    # photo_paths → list of paths to class photos
    #               e.g. ["photos/img1.jpg", "photos/img2.jpg"]
    #
    # FLOW:
    # Load database
    #       ↓
    # Process each photo
    #       ↓
    # Merge results from all photos
    #       ↓
    # Generate CSV with present/absent for ALL students
    # --------------------------------------------------------

    # STEP 1 — Load database
    database = load_database()
    if database is None:
        return

    total_students = len(database["students"])
    print(f"\n📊 Database has {total_students} registered students")

    # STEP 2 — Process each class photo
    # --------------------------------------------------------
    # all_recognized = set of roll numbers of ALL students
    # recognized across ALL photos combined
    # --------------------------------------------------------
    all_recognized = set()

    for i, photo_path in enumerate(photo_paths):
        print(f"\n🖼️  Processing photo {i+1}/{len(photo_paths)}")
        recognized = process_class_photo(photo_path, database)
        all_recognized.update(recognized)  # merge results!

    print(f"\n✅ Total recognized: {len(all_recognized)} students")

    # STEP 3 — Generate attendance CSV
    # --------------------------------------------------------
    # Create filename with today's date and time
    # e.g. attendance/2026-03-14_09-30.csv
    # --------------------------------------------------------
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M")
    csv_path = f"attendance/attendance_{timestamp}.csv"

    # STEP 4 — Write CSV file
    with open(csv_path, "w", newline="") as f:
        writer = csv.writer(f)

        # Write header row
        writer.writerow(["Roll No", "Name", "Status", "Time", "Date"])

        # Write one row per student
        for student in database["students"]:
            roll_no = student["roll_no"]
            name = student["name"]

            # Check if this student was recognized
            if roll_no in all_recognized:
                status = "P"
            else:
                status = "A"

            # Current time and date
            time_now = datetime.now().strftime("%H:%M")
            date_now = datetime.now().strftime("%Y-%m-%d")

            writer.writerow([roll_no, name, status, time_now, date_now])

    print(f"\n🎉 Attendance saved to: {csv_path}")
    print(f"   Present: {len(all_recognized)}")
    print(f"   Absent:  {total_students - len(all_recognized)}")

    return csv_path















# ============================================================
# MAIN — Run attendance system
# Add your class photo paths here
# ============================================================

if __name__ == "__main__":

    # --------------------------------------------------------
    # Add paths to your class photos here
    # You can add as many photos as you want!
    # --------------------------------------------------------
    class_photos = [
        "dataset/class-1.jpg",   # ← change these to your photos
        "dataset/class-2.jpg",   # ← change these to your photos
        "dataset/garry-2.jpg",   # ← change these to your photos

    ]

    # Filter out photos that don't exist
    # --------------------------------------------------------
    # This prevents crashes if a photo path is wrong
    # --------------------------------------------------------
    valid_photos = []
    for photo in class_photos:
        if os.path.exists(photo):
            valid_photos.append(photo)
        else:
            print(f"⚠️  Photo not found: {photo}")

    if len(valid_photos) == 0:
        print("❌ No valid photos found! Check your paths.")
    else:
        print(f"✅ Found {len(valid_photos)} valid photos")
        take_attendance(valid_photos)







