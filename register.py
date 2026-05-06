import cv2
import os
import re
import tkinter as tk
from tkinter import ttk, messagebox
import pyttsx3
import threading
import face_recognition
from PIL import Image, ImageTk


# ---------------- Voice Assistant ---------------- #
engine = pyttsx3.init()
engine.setProperty("rate", 165)


speech_lock = threading.Lock()


def speak(text):
    def run():
        with speech_lock:
            engine.stop()
            engine.say(text)
            engine.runAndWait()
    threading.Thread(target=run, daemon=True).start()


# ---------------- Validation ---------------- #
def is_alphanumeric(text):
    """Must contain BOTH letters AND numbers"""
    has_letter = bool(re.search(r'[A-Za-z]', text))
    has_number = bool(re.search(r'[0-9]', text))
    only_alphanumeric = bool(re.fullmatch(r"[A-Za-z0-9]+", text))
    return only_alphanumeric and has_letter and has_number


def is_alphabetic(text):
    return bool(re.fullmatch(r"[A-Za-z ]+", text))


# ---------------- Red Alert Popup ---------------- #
def show_error_popup(message):
    def popup():
        root = tk.Tk()
        root.overrideredirect(True)
        root.geometry("400x120+500+300")
        root.configure(bg="#d32f2f")  # Red background
        
        # Red header
        header = tk.Label(
            root,
            text="⚠ INVALID INPUT",
            fg="white",
            bg="#b71c1c",
            font=("Segoe UI", 14, "bold"),
            pady=8
        )
        header.pack(fill="x")
        
        # Error message
        tk.Label(
            root,
            text=message,
            fg="white",
            bg="#d32f2f",
            font=("Segoe UI", 11, "bold")
        ).pack(expand=True)
        
        import winsound
        winsound.MessageBeep(winsound.MB_ICONHAND)
        root.after(1700, root.destroy)  # 1.7 seconds
        root.mainloop()
    
    threading.Thread(target=popup, daemon=True).start()


# ---------------- Load Existing Encodings ---------------- #
def load_existing_encodings():
    encodings = []
    base_dir = "data/students"


    if not os.path.exists(base_dir):
        return encodings


    for student in os.listdir(base_dir):
        student_path = os.path.join(base_dir, student)
        if not os.path.isdir(student_path):
            continue


        for img in os.listdir(student_path):
            img_path = os.path.join(student_path, img)
            image = face_recognition.load_image_file(img_path)
            enc = face_recognition.face_encodings(image)
            if enc:
                encodings.append(enc[0])
                break


    return encodings


# ---------------- Capture Logic ---------------- #
def start_capture():
    roll = entry_roll.get().strip()
    name = entry_name.get().strip()

    # Remove placeholder text check
    if roll == "Alphanumerics only":
        roll = ""
    if name == "Names should be letters":
        name = ""

    # Validation for Roll Number (must be alphanumeric with BOTH letters and numbers)
    if not roll:
        show_error_popup("Roll Number cannot be empty!")
        return
    
    if not is_alphanumeric(roll):
        if roll.isdigit():
            show_error_popup("Roll Number must contain letters too!\nExample: CSE001")
        elif roll.isalpha():
            show_error_popup("Roll Number must contain numbers too!\nExample: CSE001")
        else:
            show_error_popup("Roll Number must be alphanumeric only!\nNo special characters allowed")
        return


    # Validation for Name (alphabets only)
    if not name:
        show_error_popup("Student Name cannot be empty!")
        return
    
    if not is_alphabetic(name):
        show_error_popup("Student Name must contain letters only!\nNo numbers or special characters")
        return


    # CONVERT TO PROPER FORMAT AFTER VALIDATION
    roll = roll.upper()          # 22nt1a0587 → 22NT1A0587
    name = name.title()          # pappu siva sai → Pappu Siva Sai


    speak("Capturing images")


    known_encodings = load_existing_encodings()


    cap = cv2.VideoCapture(0)
    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )


    count = 0
    MAX_IMAGES = 30
    duplicate_found = False
    current_encoding = None


    folder_name = f"{roll}___{name}"  # Triple underscore for name with spaces
    save_path = os.path.join("data", "students", folder_name)
    os.makedirs(save_path, exist_ok=True)


    while True:
        ret, frame = cap.read()
        if not ret:
            break


        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)


        faces = face_cascade.detectMultiScale(
            gray, scaleFactor=1.2, minNeighbors=5, minSize=(100, 100)
        )


        if faces is not None and len(faces) > 0 and current_encoding is None:
            encs = face_recognition.face_encodings(rgb)
            if encs:
                current_encoding = encs[0]
                matches = face_recognition.compare_faces(
                    known_encodings, current_encoding, tolerance=0.45
                )
                if True in matches:
                    duplicate_found = True
                    break


        for (x, y, w, h) in faces:
            face_img = frame[y:y+h, x:x+w]
            cv2.imwrite(f"{save_path}/{count}.jpg", face_img)
            count += 1
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 200, 0), 2)


        cv2.imshow("Student Registration", frame)


        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
        if count >= MAX_IMAGES:
            break


    cap.release()
    cv2.destroyAllWindows()


    if duplicate_found:
        speak("This face is already registered")
        messagebox.showerror(
            "Duplicate Face",
            "This student face is already registered with different credentials"
        )
        return


    speak(f"Student {name} registered successfully")
    messagebox.showinfo("Success", f"Student {name} registered successfully")

    # Keep the values in the input boxes (don't clear them)
    # Next student can edit them


# ---------------- GUI ---------------- #
root = tk.Tk()
root.title("Student Registration")
root.geometry("550x450")
root.resizable(False, False)

# Load CLEAR background image
bg_image_path = os.path.join("data", "images", "bg_image.jpg")
bg_image = Image.open(bg_image_path)
bg_image = bg_image.resize((550, 450), Image.Resampling.LANCZOS)
bg_photo = ImageTk.PhotoImage(bg_image)

# Create canvas with clear background
canvas = tk.Canvas(root, width=550, height=450, highlightthickness=0)
canvas.pack(fill="both", expand=True)

# Draw background
canvas.create_image(0, 0, image=bg_photo, anchor="nw")
canvas.image = bg_photo

# Title - Clear and visible
canvas.create_text(275, 50, text="Student Registration",
                  font=("Segoe UI", 24, "bold"), fill="Black")

# Roll Number Label
canvas.create_text(275, 120, text="Roll Number",
                  font=("Segoe UI", 11, "bold"), fill="black")

# Roll Number Entry - WHITE BOX with BLACK text
entry_roll = tk.Entry(canvas, font=("Segoe UI", 11), bg="#ffffff", fg="black",
                     width=30, bd=0, relief="flat")
canvas.create_window(275, 155, window=entry_roll, height=35)
entry_roll.insert(0, "Alphanumerics only")
entry_roll.config(fg="black")


def on_roll_focus_in(event):
    if entry_roll.get() == "Alphanumerics only":
        entry_roll.delete(0, tk.END)
        entry_roll.config(fg="black")


def on_roll_focus_out(event):
    if entry_roll.get() == "":
        entry_roll.insert(0, "Alphanumerics only")
        entry_roll.config(fg="black")


entry_roll.bind("<FocusIn>", on_roll_focus_in)
entry_roll.bind("<FocusOut>", on_roll_focus_out)

# Student Name Label
canvas.create_text(275, 215, text="Student Name",
                  font=("Segoe UI", 11, "bold"), fill="black")

# Student Name Entry - WHITE BOX with BLACK text
entry_name = tk.Entry(canvas, font=("Segoe UI", 11), bg="#ffffff", fg="black",
                     width=30, bd=0, relief="flat")
canvas.create_window(275, 250, window=entry_name, height=35)
entry_name.insert(0, "Names should be letters")
entry_name.config(fg="black")


def on_name_focus_in(event):
    if entry_name.get() == "Names should be letters":
        entry_name.delete(0, tk.END)
        entry_name.config(fg="black")


def on_name_focus_out(event):
    if entry_name.get() == "":
        entry_name.insert(0, "Names should be letters")
        entry_name.config(fg="black")


entry_name.bind("<FocusIn>", on_name_focus_in)
entry_name.bind("<FocusOut>", on_name_focus_out)

# Capture button - Sky blue with black text
capture_btn = tk.Button(
    canvas,
    text="Register Images",
    command=start_capture,
    font=("Segoe UI", 12, "bold"),
    bg="#00ddff",
    fg="black",
    activebackground="#B129FA",
    activeforeground="black",
    width=20,
    height=2,
    bd=0,
    cursor="hand2",
    relief="flat"
)
canvas.create_window(275, 335, window=capture_btn)

# Footer
canvas.create_text(275, 410, text="Press 'Q' to stop capturing",
                  font=("Segoe UI", 9), fill="white")

# ---------------- STARTUP VOICE MESSAGE ----------------
speak("Student registration opened")

root.mainloop()
