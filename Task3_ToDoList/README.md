# Task 3 — Modern To-Do List (TaskFlow)

An elegant, dark-teal themed desktop task tracking dashboard built with Python and **CustomTkinter**. The application provides complete task lifecycles (create, edit, filter, toggle, delete) paired with precise creation timestamps, interactive progress cards, and robust JSON storage.

---

## ✨ Features

- **Progress Card Dashboard**:
  - Displays dynamic text (e.g., `3 of 5 completed (60%)`).
  - Animates a custom progress bar to visually represent completion metrics.
- **Detailed Creation Timestamps**: Automatically logs and displays the exact date and time a task is added (e.g., `📅 Jun 02, 2026, 02:45 AM`).
- **Interactive Checklist Layout**:
  - Rounded CustomTkinter checkboxes to toggle completion.
  - Strikes through (`overstrike`) and dims task text instantly upon completion.
- **Filter Tabs Navigation**: Fast, styled tabs to toggle views dynamically between **All**, **Active**, and **Completed** tasks.
- **Quick Modal Editing**: 
  - Click the edit button (`✏️`) or **double-click any task title** to trigger a native CustomTkinter input dialog window and modify task descriptions.
- **Corrupt JSON File Recovery**: Automated file system protection. If the database file `todo.json` suffers corruption, the application makes a timestamped backup of the corrupt data and starts fresh, eliminating launch crashes.

---

## 🛠️ Tech Stack & Key Concepts

- **Language**: Python 3.8+
- **GUI Framework**: CustomTkinter (Scrollable frames, progress bars, dialog inputs, checkboxes)
- **Time/Data Modeling**: Python `uuid` for unique identifiers, `datetime` for precise timestamps
- **State Management**: Model-controller segregation (`Task` class and `TodoManager` manager separation)

---

## 🚀 Running the Application

Ensure you have installed the required libraries as mentioned in the root [requirements.txt](../requirements.txt):

```bash
pip install -r requirements.txt
```

Run the application using:

```bash
python Task3_ToDoList/todo.py
```

---

## 🖼️ Application Design

- **Background Color**: `#0B0F19` (Deep Obsidian Indigo-Black)
- **Card Background**: `#111827` (Muted Indigo Card Container)
- **Primary Accent**: `#0E7490` (Teal)
- **Primary Accent Hover**: `#06B6D4` (Bright Teal Cyan)
- **Success/Completed Color**: `#10B981` (Vibrant Emerald Green)
- **Muted Color**: `#9CA3AF` (Muted Slate Gray)
- **Danger Accent**: `#EF4444` (Vivid Crimson Red)
