import os
os.environ["OPENCV_VIDEOIO_PRIORITY_MSMF"] = "0"
os.environ["OPENCV_LOG_LEVEL"] = "ERROR"

from datetime import datetime, time
import tkinter as tk
from threading import Thread
import winsound
import pyttsx3
import time as time_module

# --------------- PERIOD TIMINGS (LIGHTWEIGHT - CHECK FIRST) ---------------
PERIODS = {
    1: (time(9, 10), time(10, 0)),
    2: (time(10, 0), time(10, 50)),
    3: (time(10, 50), time(11, 50)),
    4: (time(11, 50), time(12, 30)),
    "lunch": (time(12, 30), time(13, 30)),
    5: (time(13, 30), time(14, 20)),
    6: (time(14, 20), time(15, 10)),
    7: (time(15, 10), time(16, 0))
}

def get_current_period():
    """Returns current period number or None if outside periods or lunch"""
    now = datetime.now().time()
    
    for period, (start, end) in PERIODS.items():
        if start <= now < end:
            if period == "lunch":
                return "lunch"
            return period
    
    return None

# --------------- VOICE ENGINE (INIT EARLY) ---------------
engine = pyttsx3.init()
engine.setProperty("rate", 160)

def speak(text: str):
    engine.say(text)
    engine.runAndWait()

# --------------- RED ALERT POPUPS ---------------
def show_outside_hours_popup():
    def popup():
        root = tk.Tk()
        root.overrideredirect(True)
        root.geometry("420x150+500+300")
        root.configure(bg="#d32f2f")
        
        header = tk.Label(
            root,
            text="⚠ ALERT",
            fg="white",
            bg="#b71c1c",
            font=("Segoe UI", 16, "bold"),
            pady=10
        )
        header.pack(fill="x")
        
        tk.Label(
            root,
            text="Outside School Hours",
            fg="white",
            bg="#d32f2f",
            font=("Segoe UI", 14, "bold")
        ).pack(pady=(15, 5))
        
        tk.Label(
            root,
            text="No active period at this time",
            fg="white",
            bg="#d32f2f",
            font=("Segoe UI", 11)
        ).pack(pady=(0, 15))
        
        winsound.MessageBeep(winsound.MB_ICONHAND)
        root.after(3000, root.destroy)
        root.mainloop()
    
    Thread(target=popup, daemon=True).start()

def show_lunch_break_popup():
    def popup():
        root = tk.Tk()
        root.overrideredirect(True)
        root.geometry("420x150+500+300")
        root.configure(bg="#ff6f00")
        
        header = tk.Label(
            root,
            text="⚠ LUNCH BREAK",
            fg="white",
            bg="#e65100",
            font=("Segoe UI", 16, "bold"),
            pady=10
        )
        header.pack(fill="x")
        
        tk.Label(
            root,
            text="Lunch Time",
            fg="white",
            bg="#ff6f00",
            font=("Segoe UI", 14, "bold")
        ).pack(pady=(15, 5))
        
        tk.Label(
            root,
            text="Attendance not recorded during lunch",
            fg="white",
            bg="#ff6f00",
            font=("Segoe UI", 11)
        ).pack(pady=(0, 15))
        
        winsound.MessageBeep(winsound.MB_ICONHAND)
        root.after(3000, root.destroy)
        root.mainloop()
    
    Thread(target=popup, daemon=True).start()

# --------------- OTHER POPUPS FOR ATTENDANCE MARKING ---------------
def show_success_popup(roll_no: str, period: int):
    def popup():
        root = tk.Tk()
        root.overrideredirect(True)
        root.geometry("380x130+520+300")
        root.configure(bg="white")

        tk.Label(
            root,
            text=f"Attendance marked for Period {period}",
            fg="green",
            bg="white",
            font=("Segoe UI", 12, "bold")
        ).pack(pady=(20, 5))

        tk.Label(
            root,
            text=f"{roll_no}",
            fg="black",
            bg="white",
            font=("Segoe UI", 14, "bold")
        ).pack(pady=(5, 0))

        tk.Label(
            root,
            text="✔",
            fg="green",
            bg="white",
            font=("Segoe UI", 26, "bold")
        ).pack()

        winsound.MessageBeep(winsound.MB_OK)
        root.after(2000, root.destroy)
        root.mainloop()

    Thread(target=popup, daemon=True).start()


def show_already_marked_popup(roll_no: str, period: int):
    def popup():
        root = tk.Tk()
        root.overrideredirect(True)
        root.geometry("450x130+500+320")
        root.configure(bg="white")

        tk.Label(
            root,
            text=f"Attendance already marked for Period {period}",
            fg="blue",
            bg="white",
            font=("Segoe UI", 12, "bold"),
            justify="center"
        ).pack(pady=(20, 5))

        tk.Label(
            root,
            text=f"{roll_no}",
            fg="black",
            bg="white",
            font=("Segoe UI", 14, "bold")
        ).pack()

        winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
        root.after(2000, root.destroy)
        root.mainloop()

    Thread(target=popup, daemon=True).start()


def show_unregistered_popup():
    def popup():
        root = tk.Tk()
        root.overrideredirect(True)
        root.geometry("320x110+520+300")
        root.configure(bg="white")

        tk.Label(
            root,
            text="Register yourself first",
            fg="red",
            bg="white",
            font=("Segoe UI", 14, "bold")
        ).pack(expand=True)

        winsound.MessageBeep(winsound.MB_ICONHAND)
        root.after(2000, root.destroy)
        root.update_idletasks()
        root.mainloop()

    Thread(target=popup, daemon=True).start()


# --------------- CHECK PERIOD IMMEDIATELY (BEFORE HEAVY IMPORTS) ---------------
current_period = get_current_period()

if current_period is None:
    Thread(target=lambda: speak("Outside school hours. No active period at this time."), daemon=True).start()
    show_outside_hours_popup()
    time_module.sleep(4.6)
    exit()
    
elif current_period == "lunch":
    Thread(target=lambda: speak("Lunch break. Attendance not recorded during lunch."), daemon=True).start()
    show_lunch_break_popup()
    time_module.sleep(4.5)
    exit()

# If we reach here, period is valid - NOW load heavy imports
import cv2
import face_recognition
import pickle
import csv
import numpy as np

# Voice announcement for valid period
speak(f"Automatic attendance started for period {current_period}")


# --------------- MAIN FUNCTION ---------------
def main():
    # --------------- CHECK CURRENT PERIOD FIRST ---------------
    current_period = get_current_period()

    if current_period is None:
        # Voice first, then popup
        Thread(target=lambda: speak("Outside school hours. No active period at this time.")).start()
        show_outside_hours_popup()
        time_module.sleep(3)
        return
    elif current_period == "lunch":
        # Voice first, then popup
        Thread(target=lambda: speak("Lunch break. Attendance not recorded during lunch.")).start()
        show_lunch_break_popup()
        time_module.sleep(3)
        return


    # --------------- VOICE: START MESSAGE ---------------
    speak(f"Automatic attendance started for period {current_period}")

    # --------------- LOAD MODEL ---------------
    with open("model/face_encodings.pkl", "rb") as f:
        data = pickle.load(f)

    known_encodings = data["encodings"]
    known_names = data["names"]

    # --------------- ATTENDANCE FILE (PERIOD-WISE) ---------------
    today = datetime.now().strftime("%d-%m-%Y")
    os.makedirs("attendance", exist_ok=True)
    attendance_file = f"attendance/attendance_{today}.csv"

    # Track which roll_no + period combinations are already marked
    marked_periods = {}  # {roll_no: set(periods)}
    already_popup_shown = {}  # {roll_no: set(periods)}

    # Load existing attendance for today
    if os.path.exists(attendance_file):
        with open(attendance_file, "r") as f:
            reader = csv.reader(f)
            header = next(reader, None)
            for row in reader:
                if row and len(row) >= 3:
                    roll_no = row[0]
                    period_str = row[2]  # Period column
                    
                    if roll_no not in marked_periods:
                        marked_periods[roll_no] = set()
                        already_popup_shown[roll_no] = set()
                    
                    marked_periods[roll_no].add(period_str)
    else:
        # Create new file with header
        with open(attendance_file, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Roll Number", "Name", "Period", "Time"])

    # --------------- CAMERA ---------------
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

    window_name = "Automated Attendance (Period-wise)"
    cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)

    # limit: recognize at most 5 faces per frame
    MAX_FACES_PER_FRAME = 5

    # Track unregistered faces to avoid popup spam
    unregistered_shown_recently = set()
    unregistered_cooldown = {}  # {face_position: timestamp}

    # --------------- MAIN LOOP ---------------
    frame_count = 0
    while True:
        if cv2.getWindowProperty(window_name, cv2.WND_PROP_VISIBLE) < 1:
            break

        ret, frame = cap.read()
        if not ret:
            break

        frame_count += 1

        # Process every frame for smooth display, but recognize every 2nd frame for speed
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Detect faces in every frame for smooth rectangles
        locations = face_recognition.face_locations(rgb, model="hog")
        
        # Only generate encodings every 2nd frame (optimization)
        if frame_count % 2 == 0:
            encodings = face_recognition.face_encodings(rgb, locations)
        else:
            encodings = []

        # Process at most 5 faces in this frame
        face_count = 0

        for i, (top, right, bottom, left) in enumerate(locations):
            if face_count >= MAX_FACES_PER_FRAME:
                break
            
            # Skip encoding if we didn't generate them this frame
            if frame_count % 2 != 0 or i >= len(encodings):
                # Just draw rectangle without recognition
                cv2.rectangle(frame, (left, top), (right, bottom), (200, 200, 200), 2)
                continue
            
            face_count += 1
            enc = encodings[i]

            distances = face_recognition.face_distance(known_encodings, enc)
            if len(distances) == 0:
                continue

            idx = np.argmin(distances)
            min_dist = distances[idx]

            # INCREASED TOLERANCE from 0.48 to 0.50 for better angle recognition
            if min_dist < 0.50:
                # Known face
                full_name = known_names[idx]
                if "___" in full_name:
                    roll_no, student_name = full_name.split("___", 1)  # New format with spaces
                else:
                    roll_no, student_name = full_name.split("_", 1)    # Old format
                    student_name = student_name.replace("_", " ")

                # Green box for known face
                cv2.rectangle(frame, (left, top), (right, bottom), (0, 200, 0), 3)
                
                # Draw label background
                cv2.rectangle(frame, (left, top - 35), (right, top), (0, 200, 0), cv2.FILLED)
                
                label = f"{roll_no}"
                cv2.putText(
                    frame,
                    label,
                    (left + 6, top - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (255, 255, 255),
                    2,
                    cv2.LINE_AA,
                )

                period_key = f"Period {current_period}"

                # Initialize tracking for this student if needed
                if roll_no not in marked_periods:
                    marked_periods[roll_no] = set()
                    already_popup_shown[roll_no] = set()

                # 1st time for this period: mark attendance
                if period_key not in marked_periods[roll_no]:
                    time_now = datetime.now().strftime("%H:%M:%S")
                    with open(attendance_file, "a", newline="") as f:
                        csv.writer(f).writerow([roll_no, student_name, period_key, time_now])

                    marked_periods[roll_no].add(period_key)
                    show_success_popup(roll_no, current_period)

                # 2nd time for this period: show "already marked" popup once
                elif period_key not in already_popup_shown[roll_no]:
                    already_popup_shown[roll_no].add(period_key)
                    show_already_marked_popup(roll_no, current_period)

                # 3rd+ time: do nothing

            else:
                # Unknown / unregistered student
                cv2.rectangle(frame, (left, top), (right, bottom), (0, 0, 255), 3)
                
                # Draw label background
                cv2.rectangle(frame, (left, top - 35), (right, top), (0, 0, 255), cv2.FILLED)
                
                cv2.putText(
                    frame,
                    "Unregistered",
                    (left + 6, top - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (255, 255, 255),
                    2,
                    cv2.LINE_AA,
                )
                
                # Show popup only once every 5 seconds per face position
                face_position = (left, top)
                current_time = time_module.time()
                
                if face_position not in unregistered_cooldown or \
                   current_time - unregistered_cooldown[face_position] > 5.0:
                    show_unregistered_popup()
                    unregistered_cooldown[face_position] = current_time

        # Overlay info text with better styling
        info_bg_height = 50
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (frame.shape[1], info_bg_height), (0, 0, 0), -1)
        frame = cv2.addWeighted(overlay, 0.6, frame, 0.4, 0)
        
        info_text = f"Period {current_period} | Press ESC to exit"
        cv2.putText(
            frame,
            info_text,
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2,
            cv2.LINE_AA,
        )

        cv2.imshow(window_name, frame)

        # ESC to exit
        if cv2.waitKey(1) & 0xFF == 27:
            break

    # --------------- CLEAN EXIT ---------------
    cap.release()
    cv2.destroyAllWindows()
    cv2.waitKey(1)


# --------------- RUN ONLY WHEN EXECUTED DIRECTLY ---------------
if __name__ == "__main__":
    main()




