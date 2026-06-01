# CODSOFT Python Internship Projects

Welcome to my portfolio of Python projects completed during the **CODSOFT Python Internship**. This repository showcases three desktop applications built using standard Object-Oriented Programming (OOP) design patterns and a modern, premium Graphical User Interface (GUI) powered by **CustomTkinter**.

---

🚀 **Live Interactive Web Dashboard**: [cod-s-oft-2--mandeepanshuman.replit.app](https://cod-s-oft-2--mandeepanshuman.replit.app)  
*(Run, test, and experience all three applications directly inside your web browser!)*

---

## 📂 Repository Structure

```
CODSOFT/
│
├── Task1_ContactBook/
│   ├── contact_book.py      # Contact Book Application
│   ├── contacts.json        # Persistent Data Store (Auto-created)
│   └── README.md            # Detailed usage and design features
│
├── Task2_PasswordGenerator/
│   ├── password_generator.py # Robust Password Generator
│   └── README.md            # Detailed usage and design features
│
├── Task3_ToDoList/
│   ├── todo.py              # To-Do List Application
│   ├── todo.json            # Persistent Data Store (Auto-created)
│   └── README.md            # Detailed usage and design features
│
├── requirements.txt         # Project Dependencies
└── README.md                # Root Documentation (This file)
```

---

## 🛠️ Project Overviews

### 📞 1. Contact Book (`Task1_ContactBook/`)
A sleek, modern double-pane contact manager styled with a **Dark Purple theme**.
- **Core Operations**: Add, search, details view, update, and delete.
- **Dynamic Search**: Instantly filters contacts as you type.
- **Validations**: Enforces robust validations for Names, Emails, and Phone Numbers using Python `re` module.
- **Data Integrity**: JSON persistence with built-in **Corrupt JSON Recovery** logic (creates an isolated backup of corrupt files to ensure the app never crashes on launch).

### 🔐 2. Password Generator (`Task2_PasswordGenerator/`)
A secure, custom-styled password generation utility featuring a modern dark theme with **Neon Green and Blue accents**.
- **Customization**: Interactive sliders to adjust lengths (6 to 64) and checkable switches for Uppercase, Lowercase, Numbers, and Symbols.
- **Security Rating**: A dynamic **Password Strength Meter** utilizing a ruleset (Weak, Medium, Strong) that provides visual feedback (Red, Amber, Green).
- **Usability**: Single-click clipboard copying (`pyperclip` / fallback) and `Enter` key shortcut mapping.

### ✅ 3. To-Do List (`Task3_ToDoList/`)
An elegant daily checklist tracker designed around a **Dark Teal theme**.
- **Task Control**: Inline creation, editing, deleting, and status toggles.
- **Metrics**: A fluid progress bar dynamically representing the exact completion ratio.
- **Context**: Captures the exact creation timestamp for each entry.
- **Filters**: Quickly filter active tasks, completed tasks, or view all items.

---

## 🚀 Setup and Installation

All projects use **CustomTkinter** for modern, native-feeling widgets and **Pyperclip** for reliable clipboard interaction.

### Prerequisites
Make sure you have **Python 3.8 or higher** installed.

### Step 1: Clone the Repository
```bash
git clone https://github.com/your-username/CODSOFT.git
cd CODSOFT
```

### Step 2: Install Dependencies
Run the command below to install all necessary packages:
```bash
pip install -r requirements.txt
```

---

## 💻 Running the Applications

Each application runs as a standalone Python script. Open your terminal in the repository root and run:

#### **Run Contact Book**
```bash
python Task1_ContactBook/contact_book.py
```

#### **Run Password Generator**
```bash
python Task2_PasswordGenerator/password_generator.py
```

#### **Run To-Do List**
```bash
python Task3_ToDoList/todo.py
```

---

## 👨‍💻 Author
**Mandeep Anshuman**
* CODSOFT Python Intern (June 2026 Batch)
* LinkedIn: [mandeep-anshuman](https://linkedin.com/in/your-linkedin-username)
* GitHub: [@your-username](https://github.com/your-username)
