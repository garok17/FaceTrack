from deepface import DeepFace
import numpy as np

# Get embedding from rdj's registration photo directly
result = DeepFace.represent(
    img_path="dataset/rdj-1.jpg",
    model_name="Facenet",
    detector_backend="opencv",
    enforce_detection=False,
    align=True
)

print("rdj registration embedding first 5:", result[0]['embedding'][:5])
print("confidence:", result[0]['face_confidence'])

from deepface import DeepFace
import numpy as np

# Registration embedding
reg = DeepFace.represent(
    img_path="dataset/rdj-1.jpg",
    model_name="Facenet",
    detector_backend="opencv",
    enforce_detection=False,
    align=True
)

# Class photo embedding (directly from full photo)
cls = DeepFace.represent(
    img_path="dataset/class-1.jpg",
    model_name="Facenet",
    detector_backend="opencv",
    enforce_detection=False,
    align=True
)

# Compare ALL faces found in class photo
reg_emb = np.array(reg[0]['embedding'])

print(f"Faces found in class photo: {len(cls)}")
for i, face in enumerate(cls):
    cls_emb = np.array(face['embedding'])
    distance = np.linalg.norm(reg_emb - cls_emb)
    print(f"Face {i+1} distance from rdj: {distance:.2f}")
    
    
from deepface import DeepFace
import cv2
import numpy as np

faces = DeepFace.extract_faces(
    img_path="dataset/class-1.jpg",
    detector_backend="opencv",
    enforce_detection=False,
    align=True
)

for i, face in enumerate(faces):
    # Save each cropped face as separate image
    face_img = face['face']
    face_img = (face_img * 255).astype(np.uint8)
    face_img = cv2.cvtColor(face_img, cv2.COLOR_RGB2BGR)
    cv2.imwrite(f"dataset/detected_face_{i+1}.jpg", face_img)
    print(f"Face {i+1} saved! Confidence: {face['confidence']:.2f}")

print("Check dataset/ folder for detected_face_1.jpg and detected_face_2.jpg")


from deepface import DeepFace
import numpy as np

# rdj registration photo
reg = DeepFace.represent(
    img_path="dataset/rdj-1.jpg",
    model_name="Facenet",
    detector_backend="opencv",
    enforce_detection=False,
    align=True
)

# rdj's CROPPED face from class photo
cls = DeepFace.represent(
    img_path="dataset/detected_face_2.jpg",  # rdj's cropped face
    model_name="Facenet",
    detector_backend="skip",  # already cropped!
    enforce_detection=False,
    align=True
)

reg_emb = np.array(reg[0]['embedding'])
cls_emb = np.array(cls[0]['embedding'])

distance = np.linalg.norm(reg_emb - cls_emb)
print(f"rdj registration vs class photo distance: {distance:.2f}")