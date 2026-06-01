# Task 2 — Secure Password Generator

A sleek, modern slate-and-neon-themed desktop password manager built with Python, **CustomTkinter**, and **Pyperclip**. The application creates cryptographically secure passwords using OS-level entropy, validates complexity, and packages everything in a professional, responsive layout.

---

## ✨ Features

- **Cryptographically Secure Entropy**: Uses `random.SystemRandom` (which queries the operating system's hardware or random pool sources like `/dev/urandom` on Unix or `CryptGenRandom` on Windows) rather than standard pseudo-random algorithms.
- **Strict Character Class Enforcement**: Guarantees that if a class (Uppercase, Lowercase, Numbers, Symbols) is selected, at least one character from that class is placed in the final password.
- **Dynamic Slider & Input Linking**: Adjust lengths from 6 to 64 using a fluid CustomTkinter slider, or type precise integers in the input box. Both components update each other in real-time.
- **Instant Password Copy**: Combines `pyperclip` copying with standard Tkinter clipboard fallbacks, featuring nice animated button feedback (`📋 Copy` becomes `✔️ Copied!` for 2 seconds).
- **Dynamic Password Strength Meter**: Evaluates passwords dynamically as options change, styling a status indicator and a CustomTkinter ProgressBar:
  - **Weak (Red)**: Length < 8 OR only 1 option selected.
  - **Medium (Amber)**: Length 8–11 OR 2–3 options selected.
  - **Strong (Green)**: Length >= 12 AND all 4 options selected.
- **Shortcut Friendly**: Pressing the `Enter` key anywhere in the application window instantly triggers new password generation.

---

## 🛠️ Tech Stack & Key Concepts

- **Language**: Python 3.8+
- **GUI Framework**: CustomTkinter (Sleek slider, progress bars, and custom switches)
- **Clipboard Management**: Pyperclip (cross-platform copy-paste integration)
- **Security Engineering**: Standard `random.SystemRandom` and robust class sampling logic

---

## 🚀 Running the Application

Ensure you have installed the required libraries as mentioned in the root [requirements.txt](../requirements.txt):

```bash
pip install -r requirements.txt
```

Run the application using:

```bash
python Task2_PasswordGenerator/password_generator.py
```

---

## 🖼️ Application Design

- **Background Color**: `#0F172A` (Deep Slate Slate Blue-Black)
- **Card Background**: `#1E293B` (Slate Muted Card)
- **Primary Accent**: `#0EA5E9` (Neon Sky Blue)
- **Success/Strong Accent**: `#10B981` (Vibrant Emerald Green)
- **Medium Warning Accent**: `#F59E0B` (Warm Amber Orange)
- **Weak Danger Accent**: `#EF4444` (Vivid Coral Red)
