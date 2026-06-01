import random
import string
import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk

# Try to import pyperclip, fallback to built-in Tkinter clipboard if not installed
try:
    import pyperclip
    HAS_PYPERCLIP = True
except ImportError:
    HAS_PYPERCLIP = False

# Theme settings - Modern Neon Dark Mode
ctk.set_appearance_mode("dark")
COLOR_BG = "#0F172A"       # Deep Slate Blue-Grey
COLOR_CARD = "#1E293B"     # Slate Card Container
COLOR_ACCENT = "#0EA5E9"   # Neon Blue
COLOR_HOVER = "#38BDF8"    # Lighter Neon Blue Hover
COLOR_GREEN = "#10B981"    # Emerald Green
COLOR_GREEN_HOVER = "#059669" # Deep Emerald Hover
COLOR_RED = "#EF4444"      # Coral Red
COLOR_AMBER = "#F59E0B"    # Amber Orange
TEXT_WHITE = "#F8FAFC"
TEXT_MUTED = "#94A3B8"


class PasswordGenerator:
    """Handles the cryptographically secure password generation and strength analysis."""
    
    CLEAN_SYMBOLS = "!@#$%^&*()_+-=[]{}|;:,.<>?"

    @staticmethod
    def generate(length, use_upper, use_lower, use_digits, use_symbols):
        """Generates a random password ensuring selected character classes are present."""
        pools = []
        guaranteed_chars = []
        
        # We use random.SystemRandom() instead of standard random.random()
        # to query OS-level cryptographically secure entropy. This guarantees
        # mathematically unpredictable character positions for true security.
        sys_random = random.SystemRandom()

        if use_upper:
            pools.append(string.ascii_uppercase)
            guaranteed_chars.append(sys_random.choice(string.ascii_uppercase))
        if use_lower:
            pools.append(string.ascii_lowercase)
            guaranteed_chars.append(sys_random.choice(string.ascii_lowercase))
        if use_digits:
            pools.append(string.digits)
            guaranteed_chars.append(sys_random.choice(string.digits))
        if use_symbols:
            pools.append(PasswordGenerator.CLEAN_SYMBOLS)
            guaranteed_chars.append(sys_random.choice(PasswordGenerator.CLEAN_SYMBOLS))

        if not pools:
            return ""

        # Union of all active character classes
        combined_pool = "".join(pools)
        
        # Calculate remaining length to generate
        remaining_len = length - len(guaranteed_chars)
        
        if remaining_len > 0:
            fill_chars = [sys_random.choice(combined_pool) for _ in range(remaining_len)]
            password_list = guaranteed_chars + fill_chars
        else:
            # If length is shorter than selected classes, just sample from combined pool
            password_list = [sys_random.choice(combined_pool) for _ in range(length)]

        # Shuffle the list to randomize the positions of guaranteed characters
        sys_random.shuffle(password_list)
        return "".join(password_list)

    @staticmethod
    def classify_strength(length, use_upper, use_lower, use_digits, use_symbols):
        """
        Classifies strength according to rules:
        - Weak: Length < 8 OR only one character type selected.
        - Medium: Length 8–11 OR 2–3 character types selected.
        - Strong: Length >= 12 AND All 4 character types selected.
        """
        types_count = sum([use_upper, use_lower, use_digits, use_symbols])
        
        if types_count == 0:
            return "CHOOSE OPTIONS! 🧐", 0.0, TEXT_MUTED
            
        if length < 8 or types_count == 1:
            return "WEAK (Hackers are smiling! 😅)", 0.33, COLOR_RED
        elif length >= 12 and types_count == 4:
            return "STRONG (Bulletproof Shield! 🛡️)", 1.0, COLOR_GREEN
        else:
            return "MEDIUM (Getting safer! 👍)", 0.66, COLOR_AMBER


class PasswordGeneratorApp(ctk.CTk):
    """Modern CustomTkinter GUI wrapper for the secure password generator."""
    
    def __init__(self):
        super().__init__()
        
        self.title("ShieldPass — Password Generator")
        self.geometry("540x600")
        self.resizable(False, False)
        self.configure(fg_color=COLOR_BG)

        # State trackers
        self.length_var = tk.IntVar(value=12)
        self.upper_var = tk.BooleanVar(value=True)
        self.lower_var = tk.BooleanVar(value=True)
        self.digits_var = tk.BooleanVar(value=True)
        self.symbols_var = tk.BooleanVar(value=True)

        self.setup_ui()
        
        # Trace changes to update strength meter dynamically during setup
        self.length_var.trace_add("write", lambda *args: self.evaluate_strength())
        for var in (self.upper_var, self.lower_var, self.digits_var, self.symbols_var):
            var.trace_add("write", lambda *args: self.evaluate_strength())

        # Bind Enter key shortcut to generate password
        self.bind("<Return>", lambda event: self.generate_password())
        
        # Initial password generation
        self.generate_password()

    def setup_ui(self):
        """Constructs modern single-pane dashboard."""
        
        # Main container card - Styled with thin premium accent border
        self.card = ctk.CTkFrame(
            self, 
            fg_color=COLOR_CARD, 
            corner_radius=16, 
            border_width=1.5, 
            border_color=COLOR_ACCENT
        )
        self.card.pack(fill="both", expand=True, padx=25, pady=25)

        # Header Title
        self.lbl_logo = ctk.CTkLabel(
            self.card, text="🛡️ SHIELDPASS", font=ctk.CTkFont(family="Segoe UI", size=24, weight="bold"), text_color=COLOR_ACCENT
        )
        self.lbl_logo.pack(pady=(25, 2))

        self.lbl_sub = ctk.CTkLabel(
            self.card, text="Cryptographically Secure Password Utility", font=ctk.CTkFont(family="Segoe UI", size=12), text_color=TEXT_MUTED
        )
        self.lbl_sub.pack(pady=(0, 20))

        # ==========================================
        # PASSWORD DISPLAY AND COPY BOX - Framed with highlight border
        # ==========================================
        self.display_container = ctk.CTkFrame(
            self.card, 
            fg_color=COLOR_BG, 
            corner_radius=12, 
            border_width=1.5, 
            border_color="#334155", 
            height=60
        )
        self.display_container.pack(fill="x", padx=25, pady=10)
        self.display_container.pack_propagate(False)

        # Reading/display box (selectable text but not editable)
        self.ent_password = ctk.CTkEntry(
            self.display_container,
            font=ctk.CTkFont(family="Consolas", size=16, weight="bold"),
            fg_color="transparent",
            border_width=0,
            text_color=TEXT_WHITE
        )
        self.ent_password.pack(side="left", fill="both", expand=True, padx=(15, 10))

        # Copy Action button
        self.btn_copy = ctk.CTkButton(
            self.display_container,
            text="📋 Copy",
            width=80,
            height=36,
            corner_radius=6,
            fg_color=COLOR_ACCENT,
            hover_color=COLOR_HOVER,
            text_color=TEXT_WHITE,
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            command=self.copy_to_clipboard
        )
        self.btn_copy.pack(side="right", padx=(0, 12), pady=12)

        # ==========================================
        # CONTROLS PANEL
        # ==========================================
        # Horizontal Spacer
        self.spacer = ctk.CTkFrame(self.card, height=1, fg_color="#334155")
        self.spacer.pack(fill="x", padx=25, pady=15)

        # Slider and Input control for Length
        self.length_frame = ctk.CTkFrame(self.card, fg_color="transparent")
        self.length_frame.pack(fill="x", padx=25, pady=5)

        self.lbl_len = ctk.CTkLabel(
            self.length_frame, text="Password Length:", font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"), text_color=TEXT_WHITE
        )
        self.lbl_len.pack(side="left")

        # Entry for manual input
        self.ent_len = ctk.CTkEntry(
            self.length_frame,
            width=55,
            height=30,
            corner_radius=6,
            fg_color=COLOR_BG,
            border_color="#334155",
            text_color=TEXT_WHITE,
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            justify="center"
        )
        self.ent_len.pack(side="right", padx=(10, 0))
        self.ent_len.insert(0, "12")
        self.ent_len.bind("<FocusOut>", self.on_length_entry_change)
        self.ent_len.bind("<Return>", self.on_length_entry_change)

        # Slider control
        self.slider_len = ctk.CTkSlider(
            self.card,
            from_=6,
            to=64,
            number_of_steps=58,
            variable=self.length_var,
            button_color=COLOR_ACCENT,
            button_hover_color=COLOR_HOVER,
            progress_color=COLOR_ACCENT
        )
        self.slider_len.pack(fill="x", padx=25, pady=(5, 20))
        self.length_var.trace_add("write", lambda *args: self.sync_entry_from_slider())

        # Switches Container (2x2 grid)
        self.switches_frame = ctk.CTkFrame(self.card, fg_color="transparent")
        self.switches_frame.pack(fill="x", padx=25, pady=5)
        
        self.switches_frame.grid_columnconfigure(0, weight=1)
        self.switches_frame.grid_columnconfigure(1, weight=1)

        self.sw_upper = ctk.CTkSwitch(
            self.switches_frame, text="Uppercase (A-Z)", variable=self.upper_var, progress_color=COLOR_ACCENT, text_color=TEXT_WHITE
        )
        self.sw_upper.grid(row=0, column=0, sticky="w", pady=10)

        self.sw_lower = ctk.CTkSwitch(
            self.switches_frame, text="Lowercase (a-z)", variable=self.lower_var, progress_color=COLOR_ACCENT, text_color=TEXT_WHITE
        )
        self.sw_lower.grid(row=0, column=1, sticky="w", pady=10)

        self.sw_digits = ctk.CTkSwitch(
            self.switches_frame, text="Numbers (0-9)", variable=self.digits_var, progress_color=COLOR_ACCENT, text_color=TEXT_WHITE
        )
        self.sw_digits.grid(row=1, column=0, sticky="w", pady=10)

        self.sw_symbols = ctk.CTkSwitch(
            self.switches_frame, text="Symbols (!@#$)", variable=self.symbols_var, progress_color=COLOR_ACCENT, text_color=TEXT_WHITE
        )
        self.sw_symbols.grid(row=1, column=1, sticky="w", pady=10)

        # ==========================================
        # STRENGTH METER PANEL
        # ==========================================
        self.strength_container = ctk.CTkFrame(self.card, fg_color="transparent")
        self.strength_container.pack(fill="x", padx=25, pady=(15, 10))

        self.lbl_strength_title = ctk.CTkLabel(
            self.strength_container, text="Security Strength:", font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"), text_color=TEXT_MUTED
        )
        self.lbl_strength_title.pack(side="left")

        self.lbl_strength_val = ctk.CTkLabel(
            self.strength_container, text="MEDIUM", font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"), text_color=COLOR_AMBER
        )
        self.lbl_strength_val.pack(side="right")

        self.progress_strength = ctk.CTkProgressBar(
            self.card,
            height=8,
            progress_color=COLOR_AMBER,
            fg_color=COLOR_BG
        )
        self.progress_strength.pack(fill="x", padx=25, pady=(0, 20))

        # ==========================================
        # GENERATE BUTTON (Footer)
        # ==========================================
        self.btn_generate = ctk.CTkButton(
            self.card,
            text="⚡ Generate Password",
            height=48,
            corner_radius=8,
            fg_color=COLOR_GREEN,
            hover_color=COLOR_GREEN_HOVER,
            text_color=TEXT_WHITE,
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            command=self.generate_password
        )
        self.btn_generate.pack(fill="x", padx=25, pady=(5, 25))

    # ==========================================
    # LOGIC IMPLEMENTATIONS
    # ==========================================
    def sync_entry_from_slider(self):
        """Syncs the text entry with the slider's integer value."""
        try:
            val = self.length_var.get()
            self.ent_len.delete(0, "end")
            self.ent_len.insert(0, str(val))
        except tk.TclError:
            pass

    def on_length_entry_change(self, event=None):
        """Handles manual text box length entry and validates boundary inputs."""
        try:
            val = int(self.ent_len.get().strip())
            # Enforce limits 6 to 64
            if val < 6:
                val = 6
            elif val > 64:
                val = 64
            
            self.length_var.set(val)
            self.ent_len.delete(0, "end")
            self.ent_len.insert(0, str(val))
        except ValueError:
            # Reset to current slider value on input error
            self.sync_entry_from_slider()

    def evaluate_strength(self):
        """Queries model to evaluate and style strength elements dynamically."""
        try:
            length = self.length_var.get()
        except tk.TclError:
            length = 12

        use_upper = self.upper_var.get()
        use_lower = self.lower_var.get()
        use_digits = self.digits_var.get()
        use_symbols = self.symbols_var.get()

        strength_str, progress_val, color = PasswordGenerator.classify_strength(
            length, use_upper, use_lower, use_digits, use_symbols
        )

        self.lbl_strength_val.configure(text=strength_str, text_color=color)
        self.progress_strength.set(progress_val)
        self.progress_strength.configure(progress_color=color)

    def generate_password(self):
        """Validates option combinations, generates, and writes to display."""
        try:
            length = self.length_var.get()
        except tk.TclError:
            length = 12

        use_upper = self.upper_var.get()
        use_lower = self.lower_var.get()
        use_digits = self.digits_var.get()
        use_symbols = self.symbols_var.get()

        # Edge case: no options checked
        if not (use_upper or use_lower or use_digits or use_symbols):
            messagebox.showwarning("Options Error", "Please select at least one character category.")
            self.ent_password.configure(state="normal")
            self.ent_password.delete(0, "end")
            self.ent_password.configure(state="disabled")
            return

        password = PasswordGenerator.generate(length, use_upper, use_lower, use_digits, use_symbols)
        
        # Display password as selectable read-only
        self.ent_password.configure(state="normal")
        self.ent_password.delete(0, "end")
        self.ent_password.insert(0, password)
        self.ent_password.configure(state="readonly")
        
        # Highlight display container border in accent blue when successfully generated
        self.display_container.configure(border_color=COLOR_ACCENT)
        
        # Reset copy button text in case it said "Copied!"
        self.btn_copy.configure(text="📋 Copy", fg_color=COLOR_ACCENT)

    def copy_to_clipboard(self):
        """Safely saves active generated password into local clipboard."""
        password = self.ent_password.get()
        if not password:
            return

        if HAS_PYPERCLIP:
            try:
                pyperclip.copy(password)
                copied = True
            except Exception:
                copied = False
        else:
            copied = False

        # Fallback to standard Tkinter clipboard
        if not copied:
            try:
                self.clipboard_clear()
                self.clipboard_append(password)
                self.update() # update clipboard
                copied = True
            except Exception:
                copied = False

        if copied:
            self.btn_copy.configure(text="✔️ Copied!", fg_color=COLOR_GREEN)
            self.display_container.configure(border_color=COLOR_GREEN)
            
            # Revert button text and border color after 2 seconds
            self.after(2000, lambda: [
                self.btn_copy.configure(text="📋 Copy", fg_color=COLOR_ACCENT),
                self.display_container.configure(border_color=COLOR_ACCENT)
            ])
        else:
            messagebox.showerror("Error", "Unable to copy password to clipboard.")


if __name__ == "__main__":
    app = PasswordGeneratorApp()
    app.mainloop()
