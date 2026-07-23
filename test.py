import os
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '1'

from deepface import DeepFace

# Detect faces in your photo
# result = DeepFace.extract_faces(img_path="dataset/test.jpg")

# Print how many faces were found
# print(f"Faces found: {len(result)}")

# See What The Result Actually Contains
# print(result[0].keys())
# print("Face:", result[0]['face'])
# print("Face location:", result[0]['facial_area'])
# print("Confidence:", result[0]['confidence'])


# Get face encoding (the numeric fingerprint)


embedding = DeepFace.represent(
    img_path="dataset/test.jpg",    # path to image (required)
    model_name="Facenet",           # which model to use
    align=True,                     # align face before encoding?

)

print("Total numbers in encoding:", len(embedding[0]['embedding']))
print("First 5 numbers:", embedding[0]['embedding'][:5])


result = DeepFace.verify(
    img1_path="dataset/test.jpg",
    img2_path="dataset/test2.jpg",
    model_name="Facenet"
)

# Same person? True   ← ✅ both photos are you
# Distance: 0.25      ← how different the numbers are
# Threshold: 0.40     ← anything below this = same person

print("Same person?", result['verified'])
print("Distance:", result['distance'])
print("Threshold:", result['threshold'])
