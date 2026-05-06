import os
import cv2
import pickle
import face_recognition
import pyttsx3
import subprocess
from tqdm import tqdm
import numpy as np

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ---------------- FIRST VOICE (pyttsx3) ----------------
engine = pyttsx3.init()
engine.setProperty("rate", 160)
engine.say("Training model")
engine.runAndWait()

# ---------------- IMAGE QUALITY SCORING ----------------
def calculate_image_quality(image_path):
    """
    Calculate quality score based on:
    - Face detection confidence
    - Image sharpness (Laplacian variance)
    - Brightness
    """
    try:
        image = cv2.imread(image_path)
        if image is None:
            return 0
        
        # Convert to grayscale for sharpness calculation
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Sharpness: Higher Laplacian variance = sharper image
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        
        # Brightness: Check if image is not too dark or too bright
        mean_brightness = np.mean(gray)
        brightness_score = 100 - abs(mean_brightness - 127)  # Ideal: 127
        
        # Face detection confidence
        rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        face_locations = face_recognition.face_locations(rgb, model="hog")
        
        if not face_locations:
            return 0
        
        # Face size (larger face = better quality)
        top, right, bottom, left = face_locations[0]
        face_area = (bottom - top) * (right - left)
        
        # Combined quality score
        quality_score = (laplacian_var * 0.4) + (brightness_score * 0.3) + (face_area * 0.3)
        
        return quality_score
    
    except Exception as e:
        return 0


def select_best_images(person_path, max_images=5):
    """
    Select the best quality images from a student folder.
    Returns list of (image_path, quality_score) tuples
    """
    images = [img for img in os.listdir(person_path) 
             if img.lower().endswith(('.jpg', '.jpeg', '.png'))]
    
    if not images:
        return []
    
    # Calculate quality for all images
    image_scores = []
    for img in images:
        img_path = os.path.join(person_path, img)
        score = calculate_image_quality(img_path)
        if score > 0:
            image_scores.append((img_path, score))
    
    # Sort by quality (highest first) and take top 5
    image_scores.sort(key=lambda x: x[1], reverse=True)
    
    return image_scores[:max_images]


# ---------------- TRAIN MODEL ----------------
def train_model():
    dataset_path = "data/students"
    encodings = []
    names = []

    # Get list of all student folders
    student_folders = [f for f in os.listdir(dataset_path) 
                      if os.path.isdir(os.path.join(dataset_path, f))]
    
    total_students = len(student_folders)
    print(f"\n{'='*60}")
    print(f"Starting Training: {total_students} students found")
    print(f"Using 5 best quality images per student")
    print(f"{'='*60}\n")

    successful_students = 0
    total_encodings_generated = 0

    # Progress bar for students
    for person_folder in tqdm(student_folders, desc="Training Progress", 
                              unit="student", colour="green"):
        person_path = os.path.join(dataset_path, person_folder)

        if not os.path.isdir(person_path):
            continue

        # Select 5 best quality images
        best_images = select_best_images(person_path, max_images=5)
        
        if not best_images:
            print(f"\n⚠️  No valid images found for {person_folder}")
            continue

        student_encodings = []
        
        # Process each selected image
        for img_path, quality_score in best_images:
            try:
                image = cv2.imread(img_path)
                if image is None:
                    continue

                rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
                
                # Use HOG for speed, but can detect faces at various angles
                boxes = face_recognition.face_locations(rgb, model="hog")
                face_encs = face_recognition.face_encodings(rgb, boxes)

                if face_encs:
                    student_encodings.append(face_encs[0])
            
            except Exception as e:
                continue

        # Add all encodings for this student
        if student_encodings:
            encodings.extend(student_encodings)
            names.extend([person_folder] * len(student_encodings))
            successful_students += 1
            total_encodings_generated += len(student_encodings)
        else:
            print(f"\n⚠️  No face encodings generated for {person_folder}")

    if not encodings:
        print("\n❌ ERROR: No face encodings generated!")
        print("Please ensure students are registered properly.\n")
        return

    # Save model
    data = {"encodings": encodings, "names": names}

    model_dir = os.path.join(BASE_DIR, "model")
    os.makedirs(model_dir, exist_ok=True)

    model_path = os.path.join(model_dir, "face_encodings.pkl")
    with open(model_path, "wb") as f:
        pickle.dump(data, f)

    print(f"\n{'='*60}")
    print(f"✅ Model trained successfully!")
    print(f"📊 Students successfully encoded: {successful_students}/{total_students}")
    print(f"🎯 Total face encodings generated: {total_encodings_generated}")
    print(f"📈 Average encodings per student: {total_encodings_generated/successful_students:.1f}")
    print(f"💾 Model saved to: {model_path}")
    print(f"{'='*60}\n")

    # ---------------- FINAL VOICE (WINDOWS SAPI – GUARANTEED) ----------------
    subprocess.call([
        "powershell",
        "-Command",
        "Add-Type –AssemblyName System.Speech; "
        "(New-Object System.Speech.Synthesis.SpeechSynthesizer).Speak('Model trained successfully')"
    ])

# ---------------- MAIN ----------------
if __name__ == "__main__":
    train_model()




