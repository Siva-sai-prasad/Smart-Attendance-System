import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
import csv
import os
from datetime import datetime
import pandas as pd
from PIL import Image, ImageTk
import shutil
import pyttsx3
import threading

# ==================== VOICE ENGINE ====================
engine = pyttsx3.init()
engine.setProperty("rate", 160)
speech_lock = threading.Lock()

def speak(text):
    def run():
        with speech_lock:
            engine.say(text)
            engine.runAndWait()
    threading.Thread(target=run, daemon=True).start()

# ==================== ADMIN DASHBOARD CLASS ====================
class AdminDashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("Admin Dashboard - Smart Attendance System")
        self.root.geometry("1200x700")
        self.root.configure(bg="#ecf0f1")
        
        speak("Admin dashboard opened")
        
        header_frame = tk.Frame(self.root, bg="#2c3e50", height=80)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)
        
        tk.Label(header_frame, text="Admin Dashboard", font=("Segoe UI", 24, "bold"),
                bg="#2c3e50", fg="white").pack(pady=20)
        
        style = ttk.Style()
        style.theme_use('default')
        style.configure('TNotebook', background='#ecf0f1', borderwidth=0)
        style.configure('TNotebook.Tab', font=('Segoe UI', 12, 'bold'),
                       padding=[20, 10], background='#E6E6FA', anchor='center')
        style.map('TNotebook.Tab', background=[('selected', '#9370DB')],
                 foreground=[('selected', 'white')])
        style.configure("Treeview.Heading", font=('Segoe UI', 11, 'bold'))
        
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.tab1 = tk.Frame(self.notebook, bg="white")
        self.tab2 = tk.Frame(self.notebook, bg="white")
        self.tab3 = tk.Frame(self.notebook, bg="white")
        self.tab4 = tk.Frame(self.notebook, bg="white")
        self.tab5 = tk.Frame(self.notebook, bg="white")
        
        self.notebook.add(self.tab1, text=" 📊 Today's Attendance  ")
        self.notebook.add(self.tab2, text=" 📈 Statistics  ")
        self.notebook.add(self.tab3, text=" 👥 All Students  ")
        self.notebook.add(self.tab4, text=" 📅 Attendance History  ")
        self.notebook.add(self.tab5, text=" ⚙️ Management  ")
        
        self.setup_today_attendance_tab()
        self.setup_statistics_tab()
        self.setup_all_students_tab()
        self.setup_history_tab()
        self.setup_management_tab()
    
    def setup_today_attendance_tab(self):
        top_frame = tk.Frame(self.tab1, bg="white")
        top_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(top_frame, text="Today's Attendance Records", 
                font=("Segoe UI", 16, "bold"), bg="white").pack(side="left")
        
        tk.Button(top_frame, text="🔄 Refresh", command=self.refresh_today_attendance,
                 font=("Segoe UI", 10), bg="#3498db", fg="white", cursor="hand2",
                 relief="flat", padx=15, pady=5).pack(side="right", padx=5)
        
        tk.Button(top_frame, text="📥 Export to Excel", command=self.export_today_to_excel,
                 font=("Segoe UI", 10), bg="#27ae60", fg="white", cursor="hand2",
                 relief="flat", padx=15, pady=5).pack(side="right", padx=5)
        
        # Search frame
        search_frame = tk.Frame(self.tab1, bg="white")
        search_frame.pack(fill="x", padx=10, pady=5)

        tk.Label(search_frame, text="Search:", font=("Segoe UI", 10), bg="white").pack(side="left", padx=5)

        self.search_var = tk.StringVar()
        self.today_search_entry = tk.Entry(search_frame, textvariable=self.search_var, 
                                    font=("Segoe UI", 10), width=40, fg="grey")
        self.today_search_entry.pack(side="left", padx=5)

        # Placeholder text
        placeholder_text = "Search by roll number, name, or period..."
        self.today_search_entry.insert(0, placeholder_text)

        # Placeholder functionality
        def on_focus_in(event):
            if self.today_search_entry.get() == placeholder_text:
                self.today_search_entry.delete(0, tk.END)
                self.today_search_entry.config(fg="black")

        def on_focus_out(event):
            if self.today_search_entry.get() == "":
                self.today_search_entry.insert(0, placeholder_text)
                self.today_search_entry.config(fg="grey")

        self.today_search_entry.bind("<FocusIn>", on_focus_in)
        self.today_search_entry.bind("<FocusOut>", on_focus_out)

        # Real-time search
        def on_search_change(*args):
            current_text = self.search_var.get()
            if current_text != placeholder_text and current_text != "":
                self.search_today_attendance()
            elif current_text == "":
                self.refresh_today_attendance()

        self.search_var.trace("w", on_search_change)

        tree_frame = tk.Frame(self.tab1, bg="white")
        tree_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        vsb = ttk.Scrollbar(tree_frame, orient="vertical")
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal")
        
        self.today_tree = ttk.Treeview(tree_frame, columns=("Roll", "Name", "Period", "Time"),
                                       show="headings", yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        vsb.config(command=self.today_tree.yview)
        hsb.config(command=self.today_tree.xview)
        
        self.today_tree.heading("Roll", text="Roll Number")
        self.today_tree.heading("Name", text="Student Name")
        self.today_tree.heading("Period", text="Period")
        self.today_tree.heading("Time", text="Time")
        
        self.today_tree.column("Roll", width=120, anchor="center")
        self.today_tree.column("Name", width=250, anchor="w")
        self.today_tree.column("Period", width=120, anchor="center")
        self.today_tree.column("Time", width=100, anchor="center")
        
        self.today_tree.tag_configure("oddrow", background="#f9f9f9")
        self.today_tree.tag_configure("evenrow", background="white")
        
        self.today_tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        
        self.refresh_today_attendance()
    
    def refresh_today_attendance(self):
        for item in self.today_tree.get_children():
            self.today_tree.delete(item)
        
        today = datetime.now().strftime("%d-%m-%Y")
        file_path = f"attendance/attendance_{today}.csv"
        
        if os.path.exists(file_path):
            with open(file_path, 'r') as f:
                reader = csv.reader(f)
                next(reader)
                
                row_num = 0
                for row in reader:
                    if len(row) >= 4:
                        tag = "evenrow" if row_num % 2 == 0 else "oddrow"
                        self.today_tree.insert("", "end", values=row, tags=(tag,))
                        row_num += 1
            
            total_records = len(self.today_tree.get_children())
            messagebox.showinfo("Success", f"Loaded {total_records} attendance records")
        else:
            messagebox.showwarning("No Data", "No attendance records found for today")
    
    def search_today_attendance(self, *args):
        search_term = self.search_var.get().lower()
    
    # Ignore placeholder text
        placeholder_text = "search by roll number, name, or period..."
        if search_term == placeholder_text:
            return
    
        for item in self.today_tree.get_children():
            self.today_tree.delete(item)
    
        today = datetime.now().strftime("%d-%m-%Y")
        file_path = f"attendance/attendance_{today}.csv"
    
        if os.path.exists(file_path):
            with open(file_path, 'r') as f:
                reader = csv.reader(f)
                next(reader)
            
                row_num = 0
                for row in reader:
                    if len(row) >= 4:
                        if (search_term in row[0].lower() or search_term in row[1].lower() or 
                            search_term in row[2].lower()):
                            tag = "evenrow" if row_num % 2 == 0 else "oddrow"
                            self.today_tree.insert("", "end", values=row, tags=(tag,))
                            row_num += 1

    
    def export_today_to_excel(self):
        today = datetime.now().strftime("%d-%m-%Y")
        file_path = f"attendance/attendance_{today}.csv"
        
        if not os.path.exists(file_path):
            messagebox.showwarning("No Data", "No attendance records to export")
            return
        
        try:
            df = pd.read_csv(file_path)
            save_path = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
                initialfile=f"attendance_{today}.xlsx"
            )
            
            if save_path:
                df.to_excel(save_path, index=False, sheet_name="Attendance")
                messagebox.showinfo("Success", f"Exported to:\n{save_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Export failed: {e}")
    
    def setup_statistics_tab(self):
        canvas = tk.Canvas(self.tab2, bg="white")
        scrollbar = ttk.Scrollbar(self.tab2, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="white")
    
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    
        canvas.create_window((0, 0), window=scrollable_frame, anchor="n")  # Changed to "n" (north/top)
        canvas.configure(yscrollcommand=scrollbar.set)
    
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
        # Main container with CENTER alignment
        main_frame = tk.Frame(scrollable_frame, bg="white")
        main_frame.pack(fill="both", expand=True)
    
        # Title - CENTERED
        title_frame = tk.Frame(main_frame, bg="white")
        title_frame.pack(fill="x", pady=(20, 20))
    
        tk.Label(title_frame, text="Attendance Statistics Dashboard",
                font=("Segoe UI", 20, "bold"), bg="white", fg="#2c3e50").pack()
    
        # ========== SECTION 1: STAT CARDS - CENTERED ==========
        cards_container = tk.Frame(main_frame, bg="white")
        cards_container.pack(anchor="center", pady=10)  # Center anchor
    
        cards_frame = tk.Frame(cards_container, bg="white")
        cards_frame.pack()
    
        total_students = self.get_total_students()
        today_records = self.get_today_records_count()
        total_records_all_time = self.get_total_records_all_time()
    
        # Calculate unique students present today
        today = datetime.now().strftime("%d-%m-%Y")
        file_path = f"attendance/attendance_{today}.csv"
        unique_students_today = set()

        if os.path.exists(file_path):
            with open(file_path, 'r') as f:
                reader = csv.reader(f)
                next(reader)  # Skip header
                for row in reader:
                    if len(row) >= 1:
                        unique_students_today.add(row[0])  # Add roll number to set

        unique_count = len(unique_students_today)

        if total_students > 0:
            avg_attendance = round((unique_count / total_students) * 100, 1)
        else:
            avg_attendance = 0

        self.create_stat_card(cards_frame, "👥 Total Students", total_students, "#3498db", 0)
        self.create_stat_card(cards_frame, "📝 Today's Records", today_records, "#27ae60", 1)
        self.create_stat_card(cards_frame, "📊 All Time Records", total_records_all_time, "#e67e22", 2)
        self.create_stat_card(cards_frame, "📈 Today's Avg %", f"{avg_attendance}%", "#9b59b6", 3)
    
        # ========== SECTION 2: PERIOD-WISE ATTENDANCE - CENTERED ==========
        period_title_frame = tk.Frame(main_frame, bg="white")
        period_title_frame.pack(fill="x", pady=(30, 10))
    
        tk.Label(period_title_frame, text="📅 Today's Period-wise Attendance",
                font=("Segoe UI", 16, "bold"), bg="white", fg="#2c3e50").pack()
    
        period_container = tk.Frame(main_frame, bg="white")
        period_container.pack(anchor="center", pady=10)
    
        period_frame = tk.Frame(period_container, bg="white", relief="solid", bd=1)
        period_frame.pack()
    
        period_tree = ttk.Treeview(period_frame, columns=("Period", "Count", "Percentage"),
                               show="headings", height=8)
    
        period_tree.heading("Period", text="Period")
        period_tree.heading("Count", text="Students Present")
        period_tree.heading("Percentage", text="Attendance %")
    
        period_tree.column("Period", width=200, anchor="center")
        period_tree.column("Count", width=150, anchor="center")
        period_tree.column("Percentage", width=150, anchor="center")
    
        period_data = self.get_period_wise_attendance()
        for period, count in period_data.items():
            percentage = round((count / total_students * 100), 1) if total_students > 0 else 0
            period_tree.insert("", "end", values=(period, count, f"{percentage}%"))
    
        period_tree.pack(padx=10, pady=10)
    
        # ========== SECTION 3: TOP PERFORMERS - CENTERED ==========
        top_title_frame = tk.Frame(main_frame, bg="white")
        top_title_frame.pack(fill="x", pady=(30, 10))
    
        tk.Label(top_title_frame, text="🏆 Top 5 Students by Attendance",
                font=("Segoe UI", 16, "bold"), bg="white", fg="#2c3e50").pack()
    
        top_container = tk.Frame(main_frame, bg="white")
        top_container.pack(anchor="center", pady=10)
    
        top_students_frame = tk.Frame(top_container, bg="white", relief="solid", bd=1)
        top_students_frame.pack()
    
        top_tree = ttk.Treeview(top_students_frame, columns=("Rank", "Roll", "Name", "Total", "Percentage"),
                           show="headings", height=5)
    
        top_tree.heading("Rank", text="Rank")
        top_tree.heading("Roll", text="Roll Number")
        top_tree.heading("Name", text="Student Name")
        top_tree.heading("Total", text="Total Present")
        top_tree.heading("Percentage", text="Attendance %")
    
        top_tree.column("Rank", width=60, anchor="center")
        top_tree.column("Roll", width=120, anchor="center")
        top_tree.column("Name", width=200, anchor="w")
        top_tree.column("Total", width=100, anchor="center")
        top_tree.column("Percentage", width=120, anchor="center")
    
        top_students = self.get_top_students(5)
        for idx, (roll, name, total, percentage) in enumerate(top_students, 1):
            top_tree.insert("", "end", values=(idx, roll, name, total, f"{percentage}%"))
    
        top_tree.pack(padx=10, pady=10)
    
        # ========== SECTION 4: DEFAULTERS - CENTERED ==========
        defaulters_title_frame = tk.Frame(main_frame, bg="white")
        defaulters_title_frame.pack(fill="x", pady=(30, 10))
    
        tk.Label(defaulters_title_frame, text="⚠️ Defaulters (Below 75% Attendance)",
                font=("Segoe UI", 16, "bold"), bg="white", fg="#e74c3c").pack()
    
        defaulters_container = tk.Frame(main_frame, bg="white")
        defaulters_container.pack(anchor="center", pady=10)
    
        defaulters_frame = tk.Frame(defaulters_container, bg="white", relief="solid", bd=1)
        defaulters_frame.pack()
    
        defaulters_tree = ttk.Treeview(defaulters_frame, columns=("Roll", "Name", "Total", "Percentage"),
                                    show="headings", height=5)
    
        defaulters_tree.heading("Roll", text="Roll Number")
        defaulters_tree.heading("Name", text="Student Name")
        defaulters_tree.heading("Total", text="Total Present")
        defaulters_tree.heading("Percentage", text="Attendance %")
    
        defaulters_tree.column("Roll", width=120, anchor="center")
        defaulters_tree.column("Name", width=250, anchor="w")
        defaulters_tree.column("Total", width=120, anchor="center")
        defaulters_tree.column("Percentage", width=120, anchor="center")
    
        defaulters = self.get_defaulters(75)
        if defaulters:
            for roll, name, total, percentage in defaulters:
                defaulters_tree.insert("", "end", values=(roll, name, total, f"{percentage}%"))
        else:
            defaulters_tree.insert("", "end", values=("", "No defaulters found! 🎉", "", ""))
    
        defaulters_tree.pack(padx=10, pady=10)
    
        # ========== SECTION 5: RECENT ACTIVITY - CENTERED ==========
        recent_title_frame = tk.Frame(main_frame, bg="white")
        recent_title_frame.pack(fill="x", pady=(30, 10))
    
        tk.Label(recent_title_frame, text="🕒 Recent Attendance Activity (Last 10)",
                font=("Segoe UI", 16, "bold"), bg="white", fg="#2c3e50").pack()
    
        recent_container = tk.Frame(main_frame, bg="white")
        recent_container.pack(anchor="center", pady=10)
    
        recent_frame = tk.Frame(recent_container, bg="white", relief="solid", bd=1)
        recent_frame.pack()
    
        recent_tree = ttk.Treeview(recent_frame, columns=("Roll", "Name", "Period", "Time"),
                              show="headings", height=10)
    
        recent_tree.heading("Roll", text="Roll Number")
        recent_tree.heading("Name", text="Student Name")
        recent_tree.heading("Period", text="Period")
        recent_tree.heading("Time", text="Time")
    
        recent_tree.column("Roll", width=120, anchor="center")
        recent_tree.column("Name", width=250, anchor="w")
        recent_tree.column("Period", width=120, anchor="center")
        recent_tree.column("Time", width=100, anchor="center")
    
        recent_records = self.get_recent_attendance(10)
        for roll, name, period, time_stamp in recent_records:
            recent_tree.insert("", "end", values=(roll, name, period, time_stamp))
    
        recent_tree.pack(padx=10, pady=10)
    
        # ========== REFRESH BUTTON - CENTERED ==========
        button_frame = tk.Frame(main_frame, bg="white")
        button_frame.pack(pady=30)
    
        tk.Button(button_frame, text="🔄 Refresh Statistics", command=self.refresh_statistics_tab,
                font=("Segoe UI", 12, "bold"), bg="#9b59b6", fg="white", cursor="hand2",
                relief="flat", padx=30, pady=12).pack()
    
        # Enable mouse wheel scrolling
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
    
        canvas.bind_all("<MouseWheel>", on_mousewheel)

    
    def create_stat_card(self, parent, title, value, color, column):
        card = tk.Frame(parent, bg=color, relief="raised", bd=2)
        card.grid(row=0, column=column, padx=15, pady=10, sticky="ew")
        parent.grid_columnconfigure(column, weight=1)
        
        tk.Label(card, text=title, font=("Segoe UI", 12, "bold"), bg=color, fg="white").pack(pady=(15, 5))
        tk.Label(card, text=str(value), font=("Segoe UI", 28, "bold"), bg=color, fg="white").pack(pady=(5, 15))
    
    def get_total_students(self):
        data_path = "data/students"
        if os.path.exists(data_path):
            return len([d for d in os.listdir(data_path) if os.path.isdir(os.path.join(data_path, d))])
        return 0
    
    def get_today_records_count(self):
        today = datetime.now().strftime("%d-%m-%Y")
        file_path = f"attendance/attendance_{today}.csv"
        if os.path.exists(file_path):
            with open(file_path, 'r') as f:
                return sum(1 for line in f) - 1
        return 0
    
    def get_total_records_all_time(self):
        total = 0
        attendance_dir = "attendance"
        if os.path.exists(attendance_dir):
            for file in os.listdir(attendance_dir):
                if file.endswith(".csv"):
                    file_path = os.path.join(attendance_dir, file)
                    with open(file_path, 'r') as f:
                        total += sum(1 for line in f) - 1
        return total
    
    def get_period_wise_attendance(self):
        today = datetime.now().strftime("%d-%m-%Y")
        file_path = f"attendance/attendance_{today}.csv"
        period_count = {}
        
        if os.path.exists(file_path):
            with open(file_path, 'r') as f:
                reader = csv.reader(f)
                next(reader)
                for row in reader:
                    if len(row) >= 3:
                        period = row[2]
                        period_count[period] = period_count.get(period, 0) + 1
        
        return period_count
    
    def get_top_students(self, limit=5):
        attendance_dir = "attendance"
        student_attendance = {}
        
        if os.path.exists(attendance_dir):
            for file in os.listdir(attendance_dir):
                if file.endswith(".csv"):
                    file_path = os.path.join(attendance_dir, file)
                    with open(file_path, 'r') as f:
                        reader = csv.reader(f)
                        next(reader)
                        for row in reader:
                            if len(row) >= 2:
                                roll = row[0]
                                name = row[1]
                                if roll not in student_attendance:
                                    student_attendance[roll] = {"name": name, "count": 0}
                                student_attendance[roll]["count"] += 1
        
        num_days = len([f for f in os.listdir(attendance_dir) if f.endswith(".csv")]) if os.path.exists(attendance_dir) else 1
        max_possible = num_days * 7
        
        results = []
        for roll, data in student_attendance.items():
            percentage = round((data["count"] / max_possible * 100), 1) if max_possible > 0 else 0
            results.append((roll, data["name"], data["count"], percentage))
        
        results.sort(key=lambda x: x[2], reverse=True)
        return results[:limit]
    
    def get_defaulters(self, threshold=75):
        attendance_dir = "attendance"
        student_attendance = {}
        
        if os.path.exists(attendance_dir):
            for file in os.listdir(attendance_dir):
                if file.endswith(".csv"):
                    file_path = os.path.join(attendance_dir, file)
                    with open(file_path, 'r') as f:
                        reader = csv.reader(f)
                        next(reader)
                        for row in reader:
                            if len(row) >= 2:
                                roll = row[0]
                                name = row[1]
                                if roll not in student_attendance:
                                    student_attendance[roll] = {"name": name, "count": 0}
                                student_attendance[roll]["count"] += 1
        
        num_days = len([f for f in os.listdir(attendance_dir) if f.endswith(".csv")]) if os.path.exists(attendance_dir) else 1
        max_possible = num_days * 7
        
        defaulters = []
        for roll, data in student_attendance.items():
            percentage = round((data["count"] / max_possible * 100), 1) if max_possible > 0 else 0
            if percentage < threshold:
                defaulters.append((roll, data["name"], data["count"], percentage))
        
        defaulters.sort(key=lambda x: x[3])
        return defaulters
    
    def get_recent_attendance(self, limit=10):
        today = datetime.now().strftime("%d-%m-%Y")
        file_path = f"attendance/attendance_{today}.csv"
        
        recent = []
        if os.path.exists(file_path):
            with open(file_path, 'r') as f:
                reader = csv.reader(f)
                next(reader)
                for row in reader:
                    if len(row) >= 4:
                        recent.append((row[0], row[1], row[2], row[3]))
        
        return recent[-limit:][::-1] if recent else []
    
    def refresh_statistics_tab(self):
        for widget in self.tab2.winfo_children():
            widget.destroy()
        self.setup_statistics_tab()
        messagebox.showinfo("Success", "Statistics refreshed!")
    
    def setup_all_students_tab(self):
        top_frame = tk.Frame(self.tab3, bg="white")
        top_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(top_frame, text="Registered Students", 
                font=("Segoe UI", 16, "bold"), bg="white").pack(side="left")
        
        tk.Button(top_frame, text="🔄 Refresh", command=self.refresh_students_list,
                 font=("Segoe UI", 10), bg="#3498db", fg="white", cursor="hand2",
                 relief="flat", padx=15, pady=5).pack(side="right", padx=5)
        
        search_frame = tk.Frame(self.tab3, bg="white")
        search_frame.pack(fill="x", padx=10, pady=5)
        
        tk.Label(search_frame, text="Search:", font=("Segoe UI", 10), bg="white").pack(side="left", padx=5)
        
        self.student_search_var = tk.StringVar()
        self.student_search_entry = tk.Entry(search_frame, textvariable=self.student_search_var, 
                                             font=("Segoe UI", 10), width=40, fg="grey")
        self.student_search_entry.pack(side="left", padx=5)
        
        placeholder_text = "Enter student roll number or name..."
        self.student_search_entry.insert(0, placeholder_text)
        
        def on_focus_in(event):
            if self.student_search_entry.get() == placeholder_text:
                self.student_search_entry.delete(0, tk.END)
                self.student_search_entry.config(fg="black")
        
        def on_focus_out(event):
            if self.student_search_entry.get() == "":
                self.student_search_entry.insert(0, placeholder_text)
                self.student_search_entry.config(fg="grey")
        
        self.student_search_entry.bind("<FocusIn>", on_focus_in)
        self.student_search_entry.bind("<FocusOut>", on_focus_out)
        
        def on_search_change(*args):
            current_text = self.student_search_var.get()
            if current_text != placeholder_text and current_text != "":
                self.search_students()
            elif current_text == "":
                self.refresh_students_list()
        
        self.student_search_var.trace("w", on_search_change)
        
        tree_frame = tk.Frame(self.tab3, bg="white")
        tree_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        vsb = ttk.Scrollbar(tree_frame, orient="vertical")
        
        self.students_tree = ttk.Treeview(tree_frame, columns=("Roll", "Name", "Images"),
                                          show="headings", yscrollcommand=vsb.set)
        
        vsb.config(command=self.students_tree.yview)
        
        self.students_tree.heading("Roll", text="Roll Number")
        self.students_tree.heading("Name", text="Student Name")
        self.students_tree.heading("Images", text="Total Images")
        
        self.students_tree.column("Roll", width=150, anchor="center")
        self.students_tree.column("Name", width=350, anchor="w")
        self.students_tree.column("Images", width=120, anchor="center")
        
        self.students_tree.tag_configure("oddrow", background="#f9f9f9")
        self.students_tree.tag_configure("evenrow", background="white")
        
        self.students_tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        
        self.students_tree.bind("<Double-1>", self.view_student_details)
        
        self.refresh_students_list()
    
    def refresh_students_list(self):
        for item in self.students_tree.get_children():
            self.students_tree.delete(item)
        
        data_path = "data/students"
        if os.path.exists(data_path):
            row_num = 0
            for folder in sorted(os.listdir(data_path)):
                folder_path = os.path.join(data_path, folder)
                if os.path.isdir(folder_path):
                    if "____" in folder:
                        parts = folder.split("____")
                        roll = parts[0]
                        name = parts[1] if len(parts) > 1 else folder
                        name = name.replace("_", " ").title()
                    elif "_" in folder:
                        parts = folder.split("_", 1)
                        roll = parts[0]
                        name = parts[1] if len(parts) > 1 else folder
                        name = name.replace("_", " ").title()
                    else:
                        roll = folder
                        name = folder
                    
                    try:
                        image_count = len([f for f in os.listdir(folder_path) 
                                         if f.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp'))])
                    except:
                        image_count = 0
                    
                    tag = "evenrow" if row_num % 2 == 0 else "oddrow"
                    self.students_tree.insert("", "end", values=(roll, name, image_count), tags=(tag,))
                    row_num += 1
    
    def search_students(self):
        search_term = self.student_search_var.get().lower()
        placeholder_text = "enter student roll number or name..."
        
        if search_term == placeholder_text:
            self.refresh_students_list()
            return
        
        for item in self.students_tree.get_children():
            self.students_tree.delete(item)
        
        if not search_term or search_term == "":
            self.refresh_students_list()
            return
        
        data_path = "data/students"
        if os.path.exists(data_path):
            row_num = 0
            for folder in sorted(os.listdir(data_path)):
                folder_path = os.path.join(data_path, folder)
                if os.path.isdir(folder_path):
                    if "____" in folder:
                        parts = folder.split("____")
                        roll = parts[0]
                        name = parts[1] if len(parts) > 1 else folder
                        name = name.replace("_", " ").title()
                    elif "_" in folder:
                        parts = folder.split("_", 1)
                        roll = parts[0]
                        name = parts[1] if len(parts) > 1 else folder
                        name = name.replace("_", " ").title()
                    else:
                        roll = folder
                        name = folder
                    
                    if search_term in roll.lower() or search_term in name.lower():
                        try:
                            image_count = len([f for f in os.listdir(folder_path) 
                                             if f.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp'))])
                        except:
                            image_count = 0
                        
                        tag = "evenrow" if row_num % 2 == 0 else "oddrow"
                        self.students_tree.insert("", "end", values=(roll, name, image_count), tags=(tag,))
                        row_num += 1
    
    def view_student_details(self, event):
        selection = self.students_tree.selection()
        if selection:
            item = self.students_tree.item(selection[0])
            roll = item['values'][0]
            name = item['values'][1]
            
            details_window = tk.Toplevel(self.root)
            details_window.title(f"Student Details - {roll}")
            details_window.geometry("400x300")
            details_window.configure(bg="white")
            
            tk.Label(details_window, text=f"Roll Number: {roll}",
                    font=("Segoe UI", 14, "bold"), bg="white").pack(pady=10)
            tk.Label(details_window, text=f"Name: {name}",
                    font=("Segoe UI", 12), bg="white").pack(pady=5)
            
            data_path = "data/students"
            for folder in os.listdir(data_path):
                if "____" in folder:
                    folder_roll = folder.split("____")[0]
                else:
                    folder_roll = folder.split("_")[0]
                
                if folder_roll == roll:
                    folder_path = os.path.join(data_path, folder)
                    images = [f for f in os.listdir(folder_path) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
                    if images:
                        img_path = os.path.join(folder_path, images[0])
                        try:
                            img = Image.open(img_path)
                            img = img.resize((150, 150), Image.Resampling.LANCZOS)
                            photo = ImageTk.PhotoImage(img)
                            
                            img_label = tk.Label(details_window, image=photo, bg="white")
                            img_label.image = photo
                            img_label.pack(pady=10)
                        except:
                            pass
                    break
    
    def setup_history_tab(self):
        top_frame = tk.Frame(self.tab4, bg="white")
        top_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(top_frame, text="Attendance History",
                font=("Segoe UI", 16, "bold"), bg="white").pack(side="left")
        
        date_frame = tk.Frame(self.tab4, bg="white")
        date_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(date_frame, text="Select Date:", font=("Segoe UI", 10), bg="white").pack(side="left", padx=5)
        
        self.date_var = tk.StringVar()
        available_dates = self.get_available_dates()
        
        if available_dates:
            self.date_var.set(available_dates[0])
            date_dropdown = ttk.Combobox(date_frame, textvariable=self.date_var,
                                        values=available_dates, state="readonly", width=20)
            date_dropdown.pack(side="left", padx=5)
            date_dropdown.bind("<<ComboboxSelected>>", self.load_history_for_date)
        else:
            tk.Label(date_frame, text="No attendance records found",
                    font=("Segoe UI", 10), bg="white", fg="red").pack(side="left", padx=5)
        
        tk.Button(date_frame, text="📥 Export Selected Date", command=self.export_selected_date,
                 font=("Segoe UI", 10), bg="#27ae60", fg="white", cursor="hand2",
                 relief="flat", padx=15, pady=5).pack(side="right", padx=5)
        
        tree_frame = tk.Frame(self.tab4, bg="white")
        tree_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        vsb = ttk.Scrollbar(tree_frame, orient="vertical")
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal")
        
        self.history_tree = ttk.Treeview(tree_frame, columns=("Roll", "Name", "Period", "Time"),
                                         show="headings", yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        vsb.config(command=self.history_tree.yview)
        hsb.config(command=self.history_tree.xview)
        
        self.history_tree.heading("Roll", text="Roll Number")
        self.history_tree.heading("Name", text="Student Name")
        self.history_tree.heading("Period", text="Period")
        self.history_tree.heading("Time", text="Time")
        
        self.history_tree.column("Roll", width=120, anchor="center")
        self.history_tree.column("Name", width=250, anchor="w")
        self.history_tree.column("Period", width=120, anchor="center")
        self.history_tree.column("Time", width=100, anchor="center")
        
        self.history_tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        
        if available_dates:
            self.load_history_for_date(None)
    
    def get_available_dates(self):
        dates = []
        attendance_dir = "attendance"
        if os.path.exists(attendance_dir):
            for file in sorted(os.listdir(attendance_dir), reverse=True):
                if file.startswith("attendance_") and file.endswith(".csv"):
                    date = file.replace("attendance_", "").replace(".csv", "")
                    dates.append(date)
        return dates
    
    def load_history_for_date(self, event):
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)
        
        selected_date = self.date_var.get()
        file_path = f"attendance/attendance_{selected_date}.csv"
        
        if os.path.exists(file_path):
            with open(file_path, 'r') as f:
                reader = csv.reader(f)
                next(reader)
                for row in reader:
                    if len(row) >= 4:
                        self.history_tree.insert("", "end", values=row)
    
    def export_selected_date(self):
        selected_date = self.date_var.get()
        if not selected_date:
            messagebox.showwarning("No Date", "Please select a date first")
            return
        
        file_path = f"attendance/attendance_{selected_date}.csv"
        
        if not os.path.exists(file_path):
            messagebox.showwarning("No Data", "No attendance records for selected date")
            return
        
        try:
            df = pd.read_csv(file_path)
            save_path = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
                initialfile=f"attendance_{selected_date}.xlsx"
            )
            
            if save_path:
                df.to_excel(save_path, index=False, sheet_name="Attendance")
                messagebox.showinfo("Success", f"Exported to:\n{save_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Export failed: {e}")
    
    def setup_management_tab(self):
        main_frame = tk.Frame(self.tab5, bg="white")
        main_frame.pack(fill="both", expand=True, padx=40, pady=40)
        
        tk.Label(main_frame, text="System Management",
                font=("Segoe UI", 18, "bold"), bg="white").pack(pady=20)
        
        buttons_frame = tk.Frame(main_frame, bg="white")
        buttons_frame.pack(fill="both", expand=True, pady=20)
        
        tk.Button(buttons_frame, text="🗑️ Delete Student Data", command=self.delete_student,
                 font=("Segoe UI", 12), bg="#e74c3c", fg="white", cursor="hand2",
                 relief="flat", padx=30, pady=15, width=30).pack(pady=10)
        
        tk.Button(buttons_frame, text="💾 Backup All Data", command=self.backup_data,
                 font=("Segoe UI", 12), bg="#3498db", fg="white", cursor="hand2",
                 relief="flat", padx=30, pady=15, width=30).pack(pady=10)
        
        tk.Button(buttons_frame, text="🗑️ Clear Old Attendance Records", command=self.clear_old_attendance,
                 font=("Segoe UI", 12), bg="#e67e22", fg="white", cursor="hand2",
                 relief="flat", padx=30, pady=15, width=30).pack(pady=10)
        
        info_frame = tk.Frame(main_frame, bg="#ecf0f1", relief="solid", bd=1)
        info_frame.pack(fill="x", pady=20)
        
        tk.Label(info_frame, text="System Information",
                font=("Segoe UI", 12, "bold"), bg="#ecf0f1").pack(pady=10)
        
        total_students = self.get_total_students()
        total_records = self.get_total_records_all_time()
        
        tk.Label(info_frame, text=f"Total Registered Students: {total_students}",
                font=("Segoe UI", 10), bg="#ecf0f1").pack(pady=5)
        tk.Label(info_frame, text=f"Total Attendance Records: {total_records}",
                font=("Segoe UI", 10), bg="#ecf0f1").pack(pady=5)
        
        model_exists = os.path.exists("model/face_encodings.pkl")
        model_status = "✅ Trained" if model_exists else "❌ Not Trained"
        
        tk.Label(info_frame, text=f"Model Status: {model_status}",
                font=("Segoe UI", 10), bg="#ecf0f1").pack(pady=(5, 10))
    
    def delete_student(self):
        roll = simpledialog.askstring("Delete Student", "Enter Roll Number to delete:")
        
        if not roll:
            return
        
        confirm = messagebox.askyesno("Confirm Delete",
            f"Are you sure you want to delete student {roll}?\nThis will delete all their data and cannot be undone!")
        
        if not confirm:
            return
        
        data_path = "data/students"
        deleted = False
        
        if os.path.exists(data_path):
            for folder in os.listdir(data_path):
                if folder.startswith(roll):
                    folder_path = os.path.join(data_path, folder)
                    try:
                        shutil.rmtree(folder_path)
                        deleted = True
                        messagebox.showinfo("Success", f"Student {roll} deleted successfully!\n\nPlease retrain the model.")
                        self.refresh_students_list()
                        break
                    except Exception as e:
                        messagebox.showerror("Error", f"Failed to delete: {e}")
        
        if not deleted:
            messagebox.showwarning("Not Found", f"Student with roll number {roll} not found")
    
    def backup_data(self):
        backup_dir = filedialog.askdirectory(title="Select Backup Location")
        
        if not backup_dir:
            return
        
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_folder = os.path.join(backup_dir, f"attendance_backup_{timestamp}")
            os.makedirs(backup_folder, exist_ok=True)
            
            if os.path.exists("data"):
                shutil.copytree("data", os.path.join(backup_folder, "data"))
            if os.path.exists("attendance"):
                shutil.copytree("attendance", os.path.join(backup_folder, "attendance"))
            if os.path.exists("model"):
                shutil.copytree("model", os.path.join(backup_folder, "model"))
            
            messagebox.showinfo("Success", f"Backup created successfully at:\n{backup_folder}")
        except Exception as e:
            messagebox.showerror("Error", f"Backup failed: {e}")
    
    def clear_old_attendance(self):
        confirm = messagebox.askyesno("Confirm Clear",
            "This will delete ALL attendance records except today's.\nAre you sure?")
        
        if not confirm:
            return
        
        today = datetime.now().strftime("%d-%m-%Y")
        today_file = f"attendance_{today}.csv"
        deleted_count = 0
        attendance_dir = "attendance"
        
        if os.path.exists(attendance_dir):
            for file in os.listdir(attendance_dir):
                if file.endswith(".csv") and file != today_file:
                    try:
                        os.remove(os.path.join(attendance_dir, file))
                        deleted_count += 1
                    except Exception as e:
                        print(f"Error deleting {file}: {e}")
        
        messagebox.showinfo("Success", f"Deleted {deleted_count} old attendance files")

def main():
    root = tk.Tk()
    app = AdminDashboard(root)
    root.mainloop()

if __name__ == "__main__":
    main()
