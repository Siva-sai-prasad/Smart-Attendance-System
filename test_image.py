import tkinter as tk
from PIL import Image, ImageTk, ImageFilter
import os

root = tk.Tk()
root.geometry("500x580")

# Test if image loads
try:
    bg_image_path = os.path.join("data", "images", "bg_image.jpg")
    print(f"Looking for image at: {bg_image_path}")
    print(f"File exists: {os.path.exists(bg_image_path)}")
    
    bg_image = Image.open(bg_image_path)
    bg_image = bg_image.resize((500, 580), Image.Resampling.LANCZOS)
    bg_image = bg_image.filter(ImageFilter.GaussianBlur(radius=8))
    bg_photo = ImageTk.PhotoImage(bg_image)
    
    bg_label = tk.Label(root, image=bg_photo)
    bg_label.image = bg_photo
    bg_label.pack(fill="both", expand=True)
    
    print("Image loaded successfully!")
except Exception as e:
    print(f"Error: {e}")

root.mainloop()
