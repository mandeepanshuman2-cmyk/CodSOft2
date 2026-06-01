import os
import json
import uuid
import shutil
from datetime import datetime
import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk

# Theme settings - Modern Teal Theme
ctk.set_appearance_mode("dark")
COLOR_BG = "#0B0F19"       # Deep Obsidian Dark Blue
COLOR_CARD = "#111827"     # Dark Slate Grey Card
COLOR_ACCENT = "#0E7490"   # Teal
COLOR_HOVER = "#06B6D4"    # Bright Cyan/Teal Hover
COLOR_GREEN = "#10B981"    # Emerald Green
COLOR_RED = "#EF4444"      # Crimson Red
COLOR_RED_HOVER = "#DC2626"
TEXT_WHITE = "#F9FAFB"
TEXT_MUTED = "#9CA3AF"
COLOR_TAB_ACTIVE = "#1F2937"


class Task:
    """Represents a single task item."""
    def __init__(self, title, completed=False, created_at=None, task_id=None):
        self.id = task_id if task_id else str(uuid.uuid4())
        self.title = title.strip()
        self.completed = completed
        self.created_at = created_at if created_at else datetime.now().strftime("%b %d, %Y, %I:%M %p")

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "completed": self.completed,
            "created_at": self.created_at
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            title=data.get("title", ""),
            completed=data.get("completed", False),
            created_at=data.get("created_at", ""),
            task_id=data.get("id", "")
        )


class TodoManager:
    """Manages the backend collection of tasks, persistence, and state transitions."""
    def __init__(self, file_path="todo.json"):
        self.file_path = file_path
        self.tasks = []
        self.load_tasks()

    def load_tasks(self):
        """Loads tasks from local JSON storage with robust error and corruption recovery."""
        if not os.path.exists(self.file_path):
            self.tasks = []
            self.save_tasks()
            return

        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                if not isinstance(data, list):
                    raise ValueError("JSON data must be a list at root.")
                self.tasks = [Task.from_dict(item) for item in data]
        except (json.JSONDecodeError, ValueError, KeyError) as e:
            # Corruption recovery protocol
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = f"todo_corrupt_{timestamp}.json"
            try:
                shutil.copy2(self.file_path, backup_path)
                backup_msg = f"\nA backup of the corrupted file was saved as '{backup_path}'."
            except Exception:
                backup_msg = ""

            self.tasks = []
            self.save_tasks()
            
            messagebox.showerror(
                "Data Recovery",
                f"Warning: The task database file '{self.file_path}' was corrupted or invalid.\n\n"
                f"Error details: {str(e)}\n"
                f"We have recovered the system by resetting the database.{backup_msg}"
            )

    def save_tasks(self):
        """Saves tasks list into local JSON storage."""
        try:
            with open(self.file_path, "w", encoding="utf-8") as f:
                json.dump([t.to_dict() for t in self.tasks], f, indent=4, ensure_ascii=False)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save tasks: {str(e)}")

    def add_task(self, title):
        """Creates and appends a task."""
        title = title.strip()
        if not title:
            return None
        new_task = Task(title)
        # Insert newly added tasks at the top (index 0) because that's where 
        # the user's attention is focused immediately after creation.
        self.tasks.insert(0, new_task)
        self.save_tasks()
        return new_task

    def delete_task(self, task_id):
        """Deletes a task by unique ID."""
        self.tasks = [t for t in self.tasks if t.id != task_id]
        self.save_tasks()

    def edit_task(self, task_id, new_title):
        """Edits the title of a task by unique ID."""
        new_title = new_title.strip()
        if not new_title:
            return False
        for t in self.tasks:
            if t.id == task_id:
                t.title = new_title
                self.save_tasks()
                return True
        return False

    def toggle_task(self, task_id):
        """Toggles the completion state of a task."""
        for t in self.tasks:
            if t.id == task_id:
                t.completed = not t.completed
                self.save_tasks()
                return t
        return None

    def get_filtered_tasks(self, filter_mode):
        """Filters tasks by 'All', 'Active' (not completed), or 'Completed'."""
        if filter_mode == "Active":
            return [t for t in self.tasks if not t.completed]
        elif filter_mode == "Completed":
            return [t for t in self.tasks if t.completed]
        return self.tasks

    def get_progress(self):
        """Returns tuple of (completed_count, total_count, ratio_float)."""
        total = len(self.tasks)
        if total == 0:
            return 0, 0, 0.0
        completed = sum(1 for t in self.tasks if t.completed)
        return completed, total, completed / total


class TodoApp(ctk.CTk):
    """The main modern CustomTkinter graphical application for TaskFlow."""
    
    def __init__(self):
        super().__init__()

        self.title("TaskFlow — Modern To-Do List")
        self.geometry("540x650")
        self.minsize(480, 580)
        self.configure(fg_color=COLOR_BG)

        # Initialize backend
        self.db = TodoManager(file_path=os.path.join(os.path.dirname(__file__), "todo.json"))
        
        # State trackers
        self.current_filter = "All" # 'All', 'Active', 'Completed'

        self.setup_ui()
        self.refresh_ui()

    def setup_ui(self):
        """Builds modern single-pane task management interface."""
        # Top-level margin wrapper
        self.main_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.main_frame.pack(fill="both", expand=True, padx=25, pady=25)

        # Header Title
        self.lbl_header = ctk.CTkLabel(
            self.main_frame, text="✅ TASKFLOW", font=ctk.CTkFont(family="Segoe UI", size=24, weight="bold"), text_color=COLOR_HOVER
        )
        self.lbl_header.pack(anchor="w", pady=(0, 2))

        self.lbl_subtitle = ctk.CTkLabel(
            self.main_frame, text="Stay organized, productive, and focused", font=ctk.CTkFont(family="Segoe UI", size=12), text_color=TEXT_MUTED
        )
        self.lbl_subtitle.pack(anchor="w", pady=(0, 20))

        # ==========================================
        # PROGRESS CARD - Upgraded with subtle accent borders
        # ==========================================
        self.progress_card = ctk.CTkFrame(
            self.main_frame, 
            fg_color=COLOR_CARD, 
            corner_radius=14, 
            border_width=1.5, 
            border_color=COLOR_ACCENT
        )
        self.progress_card.pack(fill="x", pady=(0, 20))

        self.progress_info = ctk.CTkFrame(self.progress_card, fg_color="transparent")
        self.progress_info.pack(fill="x", padx=22, pady=(18, 10))

        self.lbl_progress_title = ctk.CTkLabel(
            self.progress_info, text="Daily Progress", font=ctk.CTkFont(family="Segoe UI", size=15, weight="bold"), text_color=TEXT_WHITE
        )
        self.lbl_progress_title.pack(side="left")

        self.lbl_progress_val = ctk.CTkLabel(
            self.progress_info, text="0 of 0 completed (0%)", font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"), text_color=COLOR_HOVER
        )
        self.lbl_progress_val.pack(side="right")

        self.progress_bar = ctk.CTkProgressBar(
            self.progress_card,
            height=12,
            corner_radius=10,
            progress_color=COLOR_ACCENT,
            fg_color=COLOR_BG
        )
        self.progress_bar.pack(fill="x", padx=22, pady=(0, 22))

        # ==========================================
        # TASK INPUT FRAME
        # ==========================================
        self.input_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.input_frame.pack(fill="x", pady=(0, 15))

        self.ent_task = ctk.CTkEntry(
            self.input_frame,
            placeholder_text="✍️ Add a new task...",
            height=44,
            corner_radius=8,
            fg_color=COLOR_CARD,
            border_color="#1F2937",
            text_color=TEXT_WHITE,
            placeholder_text_color=TEXT_MUTED
        )
        self.ent_task.pack(side="left", fill="x", expand=True, padx=(0, 10))
        # Bind Enter to add task
        self.ent_task.bind("<Return>", lambda event: self.add_new_task())

        self.btn_add = ctk.CTkButton(
            self.input_frame,
            text="+ Add",
            width=90,
            height=44,
            corner_radius=8,
            fg_color=COLOR_ACCENT,
            hover_color=COLOR_HOVER,
            text_color=TEXT_WHITE,
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            command=self.add_new_task
        )
        self.btn_add.pack(side="right")

        # ==========================================
        # TASK LIST FRAME (Scrollable) - Created early to avoid select_tab errors
        # ==========================================
        self.scroll_frame = ctk.CTkScrollableFrame(
            self.main_frame,
            fg_color="transparent",
            scrollbar_button_color=COLOR_TAB_ACTIVE,
            scrollbar_button_hover_color=COLOR_ACCENT
        )

        # ==========================================
        # TABS / FILTER FRAME
        # ==========================================
        self.tabs_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.tabs_frame.pack(fill="x", pady=(0, 10))

        self.btn_tab_all = self.create_tab_button("All", 0)
        self.btn_tab_active = self.create_tab_button("Active", 1)
        self.btn_tab_completed = self.create_tab_button("Completed", 2)

        self.select_tab("All")

        # Packed after tabs_frame to ensure correct visual stacking
        self.scroll_frame.pack(fill="both", expand=True, padx=0, pady=0)

    # Tab Helper Creator
    def create_tab_button(self, name, col_idx):
        # Configure columns equally
        self.tabs_frame.grid_columnconfigure(col_idx, weight=1)
        
        btn = ctk.CTkButton(
            self.tabs_frame,
            text=name,
            height=36,
            corner_radius=6,
            fg_color="transparent",
            hover_color=COLOR_TAB_ACTIVE,
            text_color=TEXT_MUTED,
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            command=lambda: self.select_tab(name)
        )
        btn.grid(row=0, column=col_idx, padx=4, sticky="nsew")
        return btn

    def select_tab(self, tab_name):
        """Highlights the selected filter tab and triggers view refresh."""
        self.current_filter = tab_name

        # Reset all tabs style
        for tab_btn, name in [(self.btn_tab_all, "All"), (self.btn_tab_active, "Active"), (self.btn_tab_completed, "Completed")]:
            if name == tab_name:
                tab_btn.configure(fg_color=COLOR_ACCENT, text_color=TEXT_WHITE)
            else:
                tab_btn.configure(fg_color="transparent", text_color=TEXT_MUTED)

        self.refresh_task_list()

    # ==========================================
    # LOGIC AND RENDERING FLOWS
    # ==========================================
    def refresh_ui(self):
        """Updates main progress card status and triggers list rendering."""
        # Calculate and update progress indicators
        completed, total, ratio = self.db.get_progress()
        percent = int(ratio * 100)
        
        self.lbl_progress_val.configure(
            text=f"{completed} of {total} completed ({percent}%)",
            text_color=COLOR_GREEN if percent == 100 and total > 0 else COLOR_HOVER
        )
        self.progress_bar.set(ratio)
        self.progress_bar.configure(progress_color=COLOR_GREEN if percent == 100 and total > 0 else COLOR_ACCENT)

        self.refresh_task_list()

    def refresh_task_list(self):
        """Re-draws tasks matching the selected tab filter."""
        # Clear frame
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

        filtered_tasks = self.db.get_filtered_tasks(self.current_filter)

        # Warm, encouraging, humanized empty state messages to make the UI feel friendly!
        if not filtered_tasks:
            msg = "You're all caught up! Time to grab a cup of coffee ☕"
            if self.current_filter == "Active":
                msg = "Zero active tasks! Go touch some grass or take a well-deserved nap 🍃"
            elif self.current_filter == "Completed":
                msg = "Nothing checked off yet. Let's take it one small step at a time! 🚀"

            lbl_empty = ctk.CTkLabel(
                self.scroll_frame,
                text=msg,
                font=ctk.CTkFont(family="Segoe UI", size=13, slant="italic"),
                text_color=TEXT_MUTED
            )
            lbl_empty.pack(pady=40)
            return

        # Render rows
        for task in filtered_tasks:
            self.render_task_row(task)

    def render_task_row(self, task):
        """Builds an extremely premium task row with left color-accent strips, circular toggles, and hover states."""
        row_frame = ctk.CTkFrame(
            self.scroll_frame,
            fg_color=COLOR_CARD,
            height=75,
            corner_radius=12,
            border_width=1,
            border_color="#1F2937"
        )
        row_frame.pack(fill="x", pady=6, padx=3)
        row_frame.pack_propagate(False)

        # 🌟 ELITE ADDITION: Left visual indicator strip representing task status
        strip_color = COLOR_GREEN if task.completed else COLOR_ACCENT
        self.indicator_strip = ctk.CTkFrame(
            row_frame,
            width=5,
            fg_color=strip_color,
            corner_radius=0
        )
        self.indicator_strip.pack(side="left", fill="y")

        # Left Column: Checkbox & text details
        text_container = ctk.CTkFrame(row_frame, fg_color="transparent")
        text_container.pack(side="left", fill="both", expand=True, padx=(15, 10), pady=10)

        # Strike out completed text and dim color
        title_font = ctk.CTkFont(family="Segoe UI", size=14, weight="bold", overstrike=task.completed)
        title_color = TEXT_MUTED if task.completed else TEXT_WHITE

        # Checkbox to toggle status - corner_radius=100 makes it fully circular!
        checkbox_var = tk.BooleanVar(value=task.completed)
        
        chk = ctk.CTkCheckBox(
            text_container,
            text="",
            variable=checkbox_var,
            width=24,
            checkbox_width=24,
            checkbox_height=24,
            corner_radius=100, # Circular checkboxes look extremely premium!
            fg_color=COLOR_GREEN,
            hover_color=COLOR_GREEN,
            border_color=COLOR_ACCENT,
            command=lambda t_id=task.id: self.toggle_task_status(t_id)
        )
        chk.pack(side="left", padx=(0, 12))

        # Title and creation date stacking frame
        lbl_stack = ctk.CTkFrame(text_container, fg_color="transparent")
        lbl_stack.pack(side="left", fill="both", expand=True)

        lbl_title = ctk.CTkLabel(
            lbl_stack,
            text=task.title,
            font=title_font,
            text_color=title_color,
            anchor="w",
            justify="left",
            wraplength=210
        )
        lbl_title.pack(anchor="w", pady=(0, 2))

        lbl_date = ctk.CTkLabel(
            lbl_stack,
            text=f"📅 {task.created_at}",
            font=ctk.CTkFont(family="Segoe UI", size=10),
            text_color=TEXT_MUTED,
            anchor="w"
        )
        lbl_date.pack(anchor="w")

        # Right Column: Edit & Delete Control buttons
        actions_container = ctk.CTkFrame(row_frame, fg_color="transparent")
        actions_container.pack(side="right", padx=(5, 15), pady=15)

        # Edit Button
        btn_edit = ctk.CTkButton(
            actions_container,
            text="✏️",
            width=36,
            height=36,
            corner_radius=8,
            fg_color=COLOR_TAB_ACTIVE,
            hover_color=COLOR_ACCENT,
            text_color=TEXT_WHITE,
            font=ctk.CTkFont(size=13),
            command=lambda t_id=task.id, t_title=task.title: self.prompt_edit_task(t_id, t_title)
        )
        btn_edit.pack(side="left", padx=(0, 6))

        # Delete Button
        btn_del = ctk.CTkButton(
            actions_container,
            text="🗑️",
            width=36,
            height=36,
            corner_radius=8,
            fg_color="transparent",
            hover_color=COLOR_RED,
            text_color=COLOR_RED,
            font=ctk.CTkFont(size=13),
            command=lambda t_id=task.id: self.delete_task(t_id)
        )
        btn_del.pack(side="left")

        # Double click task row text (to edit quickly)
        lbl_title.bind("<Double-Button-1>", lambda event, t_id=task.id, t_title=task.title: self.prompt_edit_task(t_id, t_title))

    # ==========================================
    # ACTION TRIGGERS
    # ==========================================
    def add_new_task(self):
        """Retrieves entry content, validates and creates task."""
        title = self.ent_task.get().strip()
        if not title:
            messagebox.showwarning("Input Error", "Task title cannot be empty.")
            return

        self.db.add_task(title)
        self.ent_task.delete(0, "end")
        self.refresh_ui()

    def delete_task(self, task_id):
        """Removes a task and refreshes UI."""
        self.db.delete_task(task_id)
        self.refresh_ui()

    def toggle_task_status(self, task_id):
        """Toggles backend task status, saving and refreshing UI components."""
        self.db.toggle_task(task_id)
        self.refresh_ui()

    def prompt_edit_task(self, task_id, current_title):
        """Opens CustomTkinter premium input modal to edit task name."""
        dialog = ctk.CTkInputDialog(
            text="Update task title:",
            title="Edit Task"
        )
        # Position dialog over main window if possible (standard Tkinter behavior handles this reasonably)
        
        # Access entered result
        new_title = dialog.get_input()
        
        if new_title is not None:
            new_title = new_title.strip()
            if not new_title:
                messagebox.showwarning("Input Error", "Task title cannot be empty.")
                return
            
            self.db.edit_task(task_id, new_title)
            self.refresh_ui()


if __name__ == "__main__":
    app = TodoApp()
    app.mainloop()
