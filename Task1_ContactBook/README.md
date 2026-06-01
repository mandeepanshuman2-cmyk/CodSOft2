# Task 1 — Modern Contact Book

A highly polished, dark-purple themed desktop application built with Python and **CustomTkinter** for modern desktop visuals. The app operates under strict OOP principles and provides reliable data persistence, search mechanics, and input validations.

---

## ✨ Features

- **Double-Pane Modern GUI Layout**:
  - **Left Sidebar**: Displays the searchable lists of contacts with clear alphabetical sort ordering. Includes a bold accent "+ Add Contact" trigger.
  - **Right Detail View**: Features elegant icons, formatted contact information, and customized controls (Edit and Delete).
- **Dynamic Search Filtering**: Searches contacts instantly in real-time as you type, matching against names and phone numbers.
- **Robust Field Validation**:
  - **Name**: Must be non-empty.
  - **Phone Number**: Evaluated against a rigorous format validation allowing digits, spaces, parentheses, dashes, and standard international indicators (`+`), with a length safety constraint between 7 and 15 digits.
  - **Email**: Optional field with standard `username@domain.com` syntax validation.
- **Corrupt JSON File Recovery**: Auto-recovering database mechanism. If the `contacts.json` structure gets corrupted or manual edits break the format, the app automatically makes a secure timestamped backup of the corrupted file (e.g. `contacts_corrupt_20260602_143000.json`) and initializes a clean file rather than crashing the system.

---

## 🛠️ Tech Stack & Key Concepts

- **Language**: Python 3.8+
- **GUI Framework**: CustomTkinter (Sleek widget customization & Native Dark Mode)
- **State Management**: Object-Oriented Design (`Contact` and `ContactBook` model separations)
- **Regular Expressions**: Python `re` module for phone & email validations
- **File System Interaction**: Safe JSON serialization & copying (`shutil` module for file backup recovery)

---

## 🚀 Running the Application

Ensure you have installed the required libraries as mentioned in the root [requirements.txt](../requirements.txt):

```bash
pip install -r requirements.txt
```

Run the application using:

```bash
python Task1_ContactBook/contact_book.py
```

---

## 🖼️ Application Design

- **Background Color**: `#120E1A` (Deep Velvet Purple Black)
- **Cards Background**: `#1F1A2B` (Muted Purple Card Container)
- **Primary Accent**: `#8B5CF6` (Vibrant Indigo Purple)
- **Success/Save Button Accent**: `#10B981` (Smooth Emerald Green)
- **Danger/Delete Button Accent**: `#EF4444` (Vivid Crimson Red)
