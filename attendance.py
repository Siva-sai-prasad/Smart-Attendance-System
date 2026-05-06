import os 
os.environ["OPENCV_VIDEOIO_PRIORITY_MSMF"] = "0"
os.environ["OPENCV_LOG_LEVEL"] = "ERROR"



import tkinter as tk
from tkinter import messagebox
import subprocess
import sys
from datetime import datetime
import pyttsx3
import threading
from PIL import Image, ImageTk, ImageFilter



# ---------------- VOICE ----------------
engine = pyttsx3.init()
engine.setProperty("rate", 160)
speech_lock = threading.Lock()



def speak(text):
    def run():
        with speech_lock:
            engine.say(text)
            engine.runAndWait()
    threading.Thread(target=run, daemon=True).start()




# ---------------- PATHS ----------------
ATTENDANCE_DIR = "attendance"
os.makedirs(ATTENDANCE_DIR, exist_ok=True)



# ---------------- AUTOMATE ATTENDANCE ----------------
def automate_attendance():
    speak("Starting attendance system")
    threading.Thread(target=lambda: subprocess.call([sys.executable, "recognize.py"]), daemon=True).start()



# ---------------- BUTTON ACTIONS ----------------
def run_register():
    speak("Opening student registration")
    subprocess.Popen([sys.executable, "register.py"])



def run_train():
    speak("Starting training")
    subprocess.Popen([sys.executable, "train.py"])



def run_attendance():
    automate_attendance()



def view_attendance():
    today = datetime.now().strftime("%d-%m-%Y")
    path = os.path.join(ATTENDANCE_DIR, f"attendance_{today}.csv")


    if not os.path.isfile(path):
        messagebox.showinfo(
            "Attendance",
            "No attendance file for today"
        )
        return


    os.startfile(path)



# ---------------- NEW: ADMIN DASHBOARD ----------------
def open_admin_dashboard():
    speak("Opening admin dashboard")
    subprocess.Popen([sys.executable, "admin_dashboard.py"])



def exit_app():
    def show_exit_popup():
        popup = tk.Tk()
        popup.overrideredirect(True)
        popup.geometry("350x120+550+350")
        popup.configure(bg="#4CAF50")
        
        tk.Label(
            popup,
            text="Exiting System",
            fg="white",
            bg="#4CAF50",
            font=("Segoe UI", 18, "bold")
        ).pack(expand=True)
        
        tk.Label(
            popup,
            text="Goodbye! 👋",
            fg="white",
            bg="#4CAF50",
            font=("Segoe UI", 12)
        ).pack()
        
        popup.after(3000, lambda: [popup.destroy(), root.destroy()])
        popup.mainloop()
    
    show_exit_popup()




# ---------------- TRANSPARENT BUTTON CLASS ----------------
class TransparentButton(tk.Canvas):
    def __init__(self, parent, text, command, width=350, height=50, **kwargs):
        tk.Canvas.__init__(self, parent, **kwargs)
        self.command = command
        self.width = width
        self.height = height
        
        self.config(highlightthickness=0, width=width, height=height)
        
        # Create transparent rounded rectangle with white border
        self.border = self.create_rounded_rect(0, 0, width, height, 
                                                radius=20, outline="white", width=2, fill="white")
        self.text = self.create_text(width/2, height/2, text=text, fill="Black", 
                                     font=("Segoe UI", 13, "bold"))
        
        # Bind events
        self.tag_bind(self.border, "<Button-1>", lambda e: command())
        self.tag_bind(self.text, "<Button-1>", lambda e: command())
        self.tag_bind(self.border, "<Enter>", self.on_enter)
        self.tag_bind(self.text, "<Enter>", self.on_enter)
        self.tag_bind(self.border, "<Leave>", self.on_leave)
        self.tag_bind(self.text, "<Leave>", self.on_leave)
        
        self.config(cursor="hand2")
    
    def create_rounded_rect(self, x1, y1, x2, y2, radius=20, **kwargs):
        points = [
            x1+radius, y1,
            x1+radius, y1,
            x2-radius, y1,
            x2-radius, y1,
            x2, y1,
            x2, y1+radius,
            x2, y1+radius,
            x2, y2-radius,
            x2, y2-radius,
            x2, y2,
            x2-radius, y2,
            x2-radius, y2,
            x1+radius, y2,
            x1+radius, y2,
            x1, y2,
            x1, y2-radius,
            x1, y2-radius,
            x1, y1+radius,
            x1, y1+radius,
            x1, y1
        ]
        return self.create_polygon(points, smooth=True, **kwargs)
    
    def on_enter(self, e):
        # Change border to thicker/brighter on hover
        self.itemconfig(self.border, width=7,outline="#000000")
    
    def on_leave(self, e):
        # Return to normal
        self.itemconfig(self.border, width=5, outline="white")



# ---------------- GUI ----------------
root = tk.Tk()
root.title("Smart Attendance System")
root.geometry("500x700")  # CHANGED: Increased height from 600 to 700
root.resizable(False, False)


# Load background image (CLEAR, no blur)
bg_image_path = os.path.join("data", "images", "bg_image.jpg")
bg_image = Image.open(bg_image_path)
bg_image = bg_image.resize((500, 700), Image.Resampling.LANCZOS)  # CHANGED: Height to 700
bg_photo = ImageTk.PhotoImage(bg_image)


# Create canvas
canvas = tk.Canvas(root, width=500, height=700, highlightthickness=0)  # CHANGED: Height to 700
canvas.pack(fill="both", expand=True)


# Draw CLEAR background
canvas.create_image(0, 0, image=bg_photo, anchor="nw")
canvas.image = bg_photo


# Draw title at TOP - CLEAR and visible
canvas.create_text(240, 40, text="Smart Attendance System", 
                  font=("Segoe UI", 22, "bold"), fill="white", 
                  anchor="center")
canvas.create_text(240, 70, text="using Face Recognition", 
                  font=("Segoe UI", 16,"bold"), fill="white", 
                  anchor="center")


# Create BLURRED container for buttons
# Crop the section where container will be
container_area = bg_image.crop((60, 160, 420, 560))  # CHANGED: Extended bottom to 520
container_blurred = container_area.filter(ImageFilter.GaussianBlur(radius=0))


# Create semi-transparent white overlay
overlay = Image.new('RGBA', container_blurred.size, (50, 100, 50, 60))
container_blurred = container_blurred.convert('RGBA')
container_final = Image.alpha_composite(container_blurred, overlay)
container_photo = ImageTk.PhotoImage(container_final)


# Draw blurred container
canvas.create_image(250, 340, image=container_photo, anchor="center")  # CHANGED: Y position to 340
canvas.container_image = container_photo


# Create TRANSPARENT buttons with WHITE borders inside container
# CHANGED: Added Admin Dashboard button
button_configs = [
    ("Register Image", run_register, 200),
    ("Train Model", run_train, 260),
    ("Automate Attendance", run_attendance, 320),
    ("Admin Dashboard", open_admin_dashboard, 380),
    ("View Attendance", view_attendance, 440),  
    ("Exit", exit_app, 500)  # CHANGED: Moved down to 500
]


buttons = []
for text, command, y_pos in button_configs:
    # Create button background from blurred area
    btn_bg_crop = container_blurred.crop((25, y_pos-145, 375, y_pos-95))
    btn_bg_photo = ImageTk.PhotoImage(btn_bg_crop)
    
    btn = TransparentButton(
        canvas,
        text=text,
        command=command,
        width=200,
        height=50
    )
    btn.bg_img = btn_bg_photo
    canvas.create_window(250, y_pos, window=btn)
    buttons.append(btn)


# Footer text
canvas.create_text(250, 630, text="© 2025 Smart Attendance System",  # CHANGED: Y position
                  font=("Segoe UI", 9), fill="white")
canvas.create_text(250, 650, text="Version 2.0 | B.Tech CSE Project",  # CHANGED: Y position
                  font=("Segoe UI", 8), fill="white")


# ---------------- STARTUP VOICE MESSAGE ----------------
speak("Student automatic attendance system activated")


root.mainloop()