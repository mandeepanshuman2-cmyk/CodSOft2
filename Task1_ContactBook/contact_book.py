import os
import re
import json
import shutil
from datetime import datetime
import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk

# Set overall appearance and theme
ctk.set_appearance_mode("dark")
# Custom color theme can be configured, but we will define specific HEX colors for a luxurious Dark Purple experience.
PURPLE_DARK_BG = "#120E1A"
PURPLE_CARD_BG = "#1F1A2B"
PURPLE_ACCENT = "#8B5CF6"
PURPLE_HOVER = "#7C3AED"
PURPLE_SELECTED = "#3B2E5C"
TEXT_WHITE = "#F3F4F6"
TEXT_GRAY = "#9CA3AF"
COLOR_RED = "#EF4444"
COLOR_RED_HOVER = "#DC2626"
COLOR_GREEN = "#10B981"
COLOR_GREEN_HOVER = "#059669"


class Contact:
    """Represents a single contact in the contact book."""
    def __init__(self, name, phone, email="", address=""):
        self.name = name.strip()
        self.phone = phone.strip()
        self.email = email.strip()
        self.address = address.strip()

    def to_dict(self):
        return {
            "name": self.name,
            "phone": self.phone,
            "email": self.email,
            "address": self.address
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            name=data.get("name", ""),
            phone=data.get("phone", ""),
            email=data.get("email", ""),
            address=data.get("address", "")
        )


class ContactBook:
    """Handles logic for loading, saving, and managing contacts, including corrupt file recovery."""
    def __init__(self, file_path="contacts.json"):
        self.file_path = file_path
        self.contacts = []
        self.load_contacts()

    def load_contacts(self):
        """Loads contacts from JSON file with safety checks and corruption recovery."""
        if not os.path.exists(self.file_path):
            self.contacts = []
            self.save_contacts()
            return

        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                if not isinstance(data, list):
                    raise ValueError("JSON data must be a list at root.")
                self.contacts = [Contact.from_dict(item) for item in data]
        except (json.JSONDecodeError, ValueError, KeyError) as e:
            # Corruption recovery protocol
            # We make a timestamped backup of the corrupted file using shutil.copy2
            # before resetting, so the user's valuable contacts aren't lost forever.
            # Rationale: Engineering with empathy and safety!
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = f"contacts_corrupt_{timestamp}.json"
            try:
                shutil.copy2(self.file_path, backup_path)
                backup_msg = f"\nA backup of the corrupted file was saved as '{backup_path}'."
            except Exception:
                backup_msg = ""
            
            # Reset to empty state
            self.contacts = []
            self.save_contacts()
            
            # Show alert to notify user
            messagebox.showerror(
                "Data Recovery",
                f"Warning: The contact database file '{self.file_path}' was corrupted or invalid.\n\n"
                f"Error details: {str(e)}\n"
                f"We have recovered the system by resetting the database.{backup_msg}"
            )

    def save_contacts(self):
        """Saves current contacts to the JSON database."""
        try:
            with open(self.file_path, "w", encoding="utf-8") as f:
                json.dump([c.to_dict() for c in self.contacts], f, indent=4, ensure_ascii=False)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save contacts: {str(e)}")

    def add_contact(self, contact):
        """Adds a contact and saves."""
        self.contacts.append(contact)
        self.sort_contacts()
        self.save_contacts()

    def update_contact(self, index, updated_contact):
        """Updates a contact at a given index and saves."""
        if 0 <= index < len(self.contacts):
            self.contacts[index] = updated_contact
            self.sort_contacts()
            self.save_contacts()
            return True
        return False

    def delete_contact(self, index):
        """Deletes a contact at a given index and saves."""
        if 0 <= index < len(self.contacts):
            self.contacts.pop(index)
            self.save_contacts()
            return True
        return False

    def sort_contacts(self):
        """Sorts contacts alphabetically by name."""
        self.contacts.sort(key=lambda c: c.name.lower())

    @staticmethod
    def validate_contact_fields(name, phone, email):
        """Validates inputs using regex. Returns (is_valid, error_message)."""
        name = name.strip()
        phone = phone.strip()
        email = email.strip()

        if not name:
            return False, "Name field cannot be empty."

        # Phone: allows digits, spaces, hyphens, parentheses, and an optional leading +
        # Length check between 7 and 15
        phone_cleaned = re.sub(r"[\s\-()]", "", phone)
        if phone_cleaned.startswith("+"):
            phone_cleaned = phone_cleaned[1:]
        if not phone_cleaned.isdigit() or not (7 <= len(phone_cleaned) <= 15):
            return False, "Phone number must contain between 7 and 15 digits.\n(Allowed characters: digits, spaces, -, (), +)"

        # Email: optional, but if entered, must be valid
        if email:
            email_regex = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
            if not re.match(email_regex, email):
                return False, "Please enter a valid email address (e.g., example@domain.com)."

        return True, ""


class ContactBookApp(ctk.CTk):
    """The main modern CustomTkinter graphical application for Contact Book."""
    def __init__(self):
        super().__init__()
        
        self.title("Elegance Contacts")
        self.geometry("900x600")
        self.minsize(850, 550)
        self.configure(fg_color=PURPLE_DARK_BG)

        # Initialize backend
        self.db = ContactBook(file_path=os.path.join(os.path.dirname(__file__), "contacts.json"))
        
        # State tracking
        self.selected_contact_index = None # Index in full list
        self.filtered_contact_indices = [] # Indices of currently searched contacts
        
        # GUI construction
        self.setup_ui()
        self.refresh_contact_list()

    def setup_ui(self):
        """Builds the split-screen sidebar and detail layout."""
        # Grid layout config: Sidebar is column 0, main panel is column 1
        self.grid_columnconfigure(0, weight=4, minsize=320)
        self.grid_columnconfigure(1, weight=6, minsize=480)
        self.grid_rowconfigure(0, weight=1)

        # ==========================================
        # LEFT PANEL: SIDEBAR (List & Search)
        # ==========================================
        self.sidebar_frame = ctk.CTkFrame(self, fg_color=PURPLE_CARD_BG, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)
        
        # Title header
        self.sidebar_header = ctk.CTkLabel(
            self.sidebar_frame, 
            text="ELEGANCE CONTACTS", 
            font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"),
            text_color=PURPLE_ACCENT
        )
        self.sidebar_header.pack(fill="x", padx=20, pady=(25, 15))

        # Search box
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *args: self.filter_contacts())
        self.search_entry = ctk.CTkEntry(
            self.sidebar_frame,
            textvariable=self.search_var,
            placeholder_text="🔍 Search contacts...",
            height=40,
            corner_radius=8,
            border_color=PURPLE_SELECTED,
            fg_color=PURPLE_DARK_BG,
            text_color=TEXT_WHITE,
            placeholder_text_color=TEXT_GRAY
        )
        self.search_entry.pack(fill="x", padx=20, pady=(0, 15))

        # Contact rows scrollable container
        self.scroll_frame = ctk.CTkScrollableFrame(
            self.sidebar_frame,
            fg_color="transparent",
            scrollbar_button_color=PURPLE_SELECTED,
            scrollbar_button_hover_color=PURPLE_ACCENT
        )
        self.scroll_frame.pack(fill="both", expand=True, padx=10, pady=0)

        # "Add New Contact" sidebar footer button
        self.btn_add_new = ctk.CTkButton(
            self.sidebar_frame,
            text="+ Add Contact",
            height=45,
            corner_radius=8,
            fg_color=PURPLE_ACCENT,
            hover_color=PURPLE_HOVER,
            text_color=TEXT_WHITE,
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            command=self.show_add_form
        )
        self.btn_add_new.pack(fill="x", padx=20, pady=20)

        # ==========================================
        # RIGHT PANEL: DETAIL VIEW / FORM VIEW
        # ==========================================
        self.main_container = ctk.CTkFrame(self, fg_color=PURPLE_DARK_BG)
        self.main_container.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.main_container.grid_rowconfigure(0, weight=1)
        self.main_container.grid_columnconfigure(0, weight=1)

        # Frame 1: Blank Splash screen (default)
        self.splash_frame = ctk.CTkFrame(self.main_container, fg_color=PURPLE_CARD_BG, corner_radius=12)
        self.splash_frame.grid(row=0, column=0, sticky="nsew")
        
        self.splash_lbl = ctk.CTkLabel(
            self.splash_frame,
            text="🗂️\n\nWelcome to Elegance Contacts\n\nSelect a contact from the list\nor click '+ Add Contact' to begin!\n\n(No entries? Time to make some new friends! 🤝)",
            font=ctk.CTkFont(family="Segoe UI", size=15),
            text_color=TEXT_GRAY,
            justify="center"
        )
        self.splash_lbl.place(relx=0.5, rely=0.5, anchor="center")

        # Frame 2: Contact Details Display Card
        self.detail_frame = ctk.CTkFrame(self.main_container, fg_color=PURPLE_CARD_BG, corner_radius=12)
        
        # Details UI Labels
        self.lbl_detail_avatar = ctk.CTkLabel(
            self.detail_frame, text="👤", font=ctk.CTkFont(size=64), text_color=PURPLE_ACCENT
        )
        self.lbl_detail_avatar.pack(pady=(40, 10))

        self.lbl_detail_name = ctk.CTkLabel(
            self.detail_frame, text="Contact Name", font=ctk.CTkFont(family="Segoe UI", size=24, weight="bold"), text_color=TEXT_WHITE
        )
        self.lbl_detail_name.pack(pady=(0, 20))

        # Divider line
        self.divider = ctk.CTkFrame(self.detail_frame, height=2, fg_color=PURPLE_SELECTED)
        self.divider.pack(fill="x", padx=40, pady=10)

        # Informational Panel
        self.info_grid = ctk.CTkFrame(self.detail_frame, fg_color="transparent")
        self.info_grid.pack(fill="both", expand=True, padx=40, pady=10)
        
        # Grid details setup
        self.info_grid.columnconfigure(0, weight=3)
        self.info_grid.columnconfigure(1, weight=7)
        
        self.create_detail_row(self.info_grid, "Phone:", "lbl_val_phone", 0)
        self.create_detail_row(self.info_grid, "Email:", "lbl_val_email", 1)
        self.create_detail_row(self.info_grid, "Address:", "lbl_val_address", 2)

        # Buttons at bottom of details view
        self.detail_buttons = ctk.CTkFrame(self.detail_frame, fg_color="transparent")
        self.detail_buttons.pack(fill="x", padx=40, pady=(0, 40))

        self.btn_edit = ctk.CTkButton(
            self.detail_buttons,
            text="✏️ Edit",
            height=40,
            fg_color=PURPLE_SELECTED,
            hover_color=PURPLE_ACCENT,
            text_color=TEXT_WHITE,
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            command=self.show_edit_form
        )
        self.btn_edit.pack(side="left", expand=True, fill="x", padx=(0, 10))

        self.btn_delete = ctk.CTkButton(
            self.detail_buttons,
            text="🗑️ Delete",
            height=40,
            fg_color="transparent",
            border_color=COLOR_RED,
            border_width=2,
            hover_color=COLOR_RED_HOVER,
            text_color=TEXT_WHITE,
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            command=self.confirm_delete
        )
        self.btn_delete.pack(side="right", expand=True, fill="x", padx=(10, 0))

        # Frame 3: Edit / Add Form Frame
        self.form_frame = ctk.CTkFrame(self.main_container, fg_color=PURPLE_CARD_BG, corner_radius=12)
        
        self.lbl_form_title = ctk.CTkLabel(
            self.form_frame, text="Add New Contact", font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"), text_color=PURPLE_ACCENT
        )
        self.lbl_form_title.pack(pady=(30, 20))

        # Form Inputs Scrollable Box to ensure fit
        self.form_fields = ctk.CTkFrame(self.form_frame, fg_color="transparent")
        self.form_fields.pack(fill="both", expand=True, padx=40, pady=10)

        # Setup form entries
        self.ent_name = self.create_form_row(self.form_fields, "Name *:", "Enter full name")
        self.ent_phone = self.create_form_row(self.form_fields, "Phone *:", "Enter phone number")
        self.ent_email = self.create_form_row(self.form_fields, "Email:", "Enter email address")
        self.ent_address = self.create_form_row(self.form_fields, "Address:", "Enter physical address")

        # Buttons at bottom of form
        self.form_buttons = ctk.CTkFrame(self.form_frame, fg_color="transparent")
        self.form_buttons.pack(fill="x", padx=40, pady=(0, 30))

        self.btn_save = ctk.CTkButton(
            self.form_buttons,
            text="💾 Save",
            height=40,
            fg_color=COLOR_GREEN,
            hover_color=COLOR_GREEN_HOVER,
            text_color=TEXT_WHITE,
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            command=self.save_form
        )
        self.btn_save.pack(side="left", expand=True, fill="x", padx=(0, 10))

        self.btn_cancel = ctk.CTkButton(
            self.form_buttons,
            text="❌ Cancel",
            height=40,
            fg_color=PURPLE_SELECTED,
            hover_color=PURPLE_DARK_BG,
            text_color=TEXT_WHITE,
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"),
            command=self.cancel_form
        )
        self.btn_cancel.pack(side="right", expand=True, fill="x", padx=(10, 0))

    # Helper method to create rows in details screen
    def create_detail_row(self, parent, label_text, attr_name, row_idx):
        lbl_title = ctk.CTkLabel(
            parent, text=label_text, font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"), text_color=TEXT_GRAY, anchor="w", justify="left"
        )
        lbl_title.grid(row=row_idx, column=0, sticky="nw", pady=15)

        lbl_value = ctk.CTkLabel(
            parent, text="", font=ctk.CTkFont(family="Segoe UI", size=14), text_color=TEXT_WHITE, anchor="w", justify="left", wraplength=260
        )
        lbl_value.grid(row=row_idx, column=1, sticky="nw", pady=15)
        setattr(self, attr_name, lbl_value)

    # Helper method to create inputs in form screen
    def create_form_row(self, parent, label_text, placeholder):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", pady=8)

        lbl = ctk.CTkLabel(
            row, text=label_text, font=ctk.CTkFont(family="Segoe UI", size=13, weight="bold"), text_color=TEXT_GRAY, width=90, anchor="w"
        )
        lbl.pack(side="left", padx=(0, 10))

        ent = ctk.CTkEntry(
            row,
            placeholder_text=placeholder,
            height=36,
            corner_radius=6,
            fg_color=PURPLE_DARK_BG,
            border_color=PURPLE_SELECTED,
            text_color=TEXT_WHITE,
            placeholder_text_color=TEXT_GRAY
        )
        ent.pack(side="left", fill="x", expand=True)
        return ent

    # ==========================================
    # LOGIC AND VIEW TRANSITIONS
    # ==========================================
    def refresh_contact_list(self):
        """Re-draws all contacts in the sidebar, matching the search criteria."""
        # Clear current buttons
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

        search_query = self.search_var.get().strip().lower()
        self.filtered_contact_indices = []

        # Find matching indices
        for idx, contact in enumerate(self.db.contacts):
            if not search_query or search_query in contact.name.lower() or search_query in contact.phone:
                self.filtered_contact_indices.append(idx)

        # If no contacts match, show empty label
        if not self.filtered_contact_indices:
            lbl_empty = ctk.CTkLabel(
                self.scroll_frame,
                text="No matching contacts. Double-check spelling! 🔍",
                font=ctk.CTkFont(family="Segoe UI", size=13, slant="italic"),
                text_color=TEXT_GRAY
            )
            lbl_empty.pack(pady=30)
            return

        # Render rows
        for idx in self.filtered_contact_indices:
            contact = self.db.contacts[idx]
            
            # Select background based on whether it is currently selected
            is_selected = (idx == self.selected_contact_index)
            bg = PURPLE_SELECTED if is_selected else "transparent"
            border_w = 1 if is_selected else 0

            # Custom card item for row
            row_btn = ctk.CTkFrame(
                self.scroll_frame, 
                fg_color=bg, 
                border_color=PURPLE_ACCENT, 
                border_width=border_w, 
                height=60, 
                corner_radius=10,
                cursor="hand2"
            )
            row_btn.pack(fill="x", pady=5, padx=3)
            row_btn.pack_propagate(False)

            # 🌟 Left vertical indicator bar on selected card to unify design system
            if is_selected:
                indicator = ctk.CTkFrame(row_btn, width=4, fg_color=PURPLE_ACCENT, corner_radius=0)
                indicator.pack(side="left", fill="y")

            # Labels inside row card
            lbl_name = ctk.CTkLabel(
                row_btn,
                text=contact.name,
                font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
                text_color=TEXT_WHITE,
                anchor="w"
            )
            lbl_name.pack(fill="x", padx=15, pady=(8, 2))

            lbl_phone = ctk.CTkLabel(
                row_btn,
                text=contact.phone,
                font=ctk.CTkFont(family="Segoe UI", size=12),
                text_color=PURPLE_ACCENT if is_selected else TEXT_GRAY,
                anchor="w"
            )
            lbl_phone.pack(fill="x", padx=15, pady=(0, 8))

            # Bind mouse clicks to select contact
            for widget in (row_btn, lbl_name, lbl_phone):
                widget.bind("<Button-1>", lambda event, i=idx: self.select_contact(i))

    def select_contact(self, index):
        """Displays details of the selected contact."""
        self.selected_contact_index = index
        contact = self.db.contacts[index]

        # Populate labels
        self.lbl_detail_name.configure(text=contact.name)
        self.lbl_val_phone.configure(text=contact.phone)
        self.lbl_val_email.configure(text=contact.email if contact.email else "—")
        self.lbl_val_address.configure(text=contact.address if contact.address else "—")

        # Display Frame
        self.splash_frame.grid_forget()
        self.form_frame.grid_forget()
        self.detail_frame.grid(row=0, column=0, sticky="nsew")

        # Re-render contact list to highlight selected item
        self.refresh_contact_list()

    def show_add_form(self):
        """Configures and displays the form in 'Add New' mode."""
        self.selected_contact_index = None
        self.refresh_contact_list()

        self.lbl_form_title.configure(text="Add New Contact")
        
        # Clear fields
        self.ent_name.delete(0, "end")
        self.ent_phone.delete(0, "end")
        self.ent_email.delete(0, "end")
        self.ent_address.delete(0, "end")

        # Show Frame
        self.splash_frame.grid_forget()
        self.detail_frame.grid_forget()
        self.form_frame.grid(row=0, column=0, sticky="nsew")

    def show_edit_form(self):
        """Configures and displays the form in 'Edit/Update' mode."""
        if self.selected_contact_index is None:
            return

        contact = self.db.contacts[self.selected_contact_index]
        self.lbl_form_title.configure(text="Edit Contact")

        # Populate fields
        self.ent_name.delete(0, "end")
        self.ent_name.insert(0, contact.name)

        self.ent_phone.delete(0, "end")
        self.ent_phone.insert(0, contact.phone)

        self.ent_email.delete(0, "end")
        self.ent_email.insert(0, contact.email)

        self.ent_address.delete(0, "end")
        self.ent_address.insert(0, contact.address)

        # Show Frame
        self.splash_frame.grid_forget()
        self.detail_frame.grid_forget()
        self.form_frame.grid(row=0, column=0, sticky="nsew")

    def cancel_form(self):
        """Cancels inputs and goes back to previous screen."""
        if self.selected_contact_index is not None:
            self.select_contact(self.selected_contact_index)
        else:
            self.show_splash()

    def show_splash(self):
        self.detail_frame.grid_forget()
        self.form_frame.grid_forget()
        self.splash_frame.grid(row=0, column=0, sticky="nsew")

    def filter_contacts(self):
        """Handles key-release search trace to refresh list items dynamically."""
        self.refresh_contact_list()

    def save_form(self):
        """Performs validations and commits adding or updating contact."""
        name = self.ent_name.get()
        phone = self.ent_phone.get()
        email = self.ent_email.get()
        address = self.ent_address.get()

        # Validate entries
        is_valid, err_msg = ContactBook.validate_contact_fields(name, phone, email)
        if not is_valid:
            messagebox.showwarning("Validation Error", err_msg)
            return

        new_contact = Contact(name, phone, email, address)

        if self.lbl_form_title.cget("text") == "Add New Contact":
            # Add operation
            self.db.add_contact(new_contact)
            
            # Find the new index of the added contact since list gets sorted
            new_idx = next(i for i, c in enumerate(self.db.contacts) if c.name == new_contact.name and c.phone == new_contact.phone)
            self.select_contact(new_idx)
            messagebox.showinfo("Success", "Contact added successfully.")
        else:
            # Update operation
            if self.selected_contact_index is not None:
                self.db.update_contact(self.selected_contact_index, new_contact)
                # Find the index of updated contact in sorted database
                new_idx = next(i for i, c in enumerate(self.db.contacts) if c.name == new_contact.name and c.phone == new_contact.phone)
                self.select_contact(new_idx)
                messagebox.showinfo("Success", "Contact updated successfully.")

    def confirm_delete(self):
        """Requests deletion confirmation before removing contact."""
        if self.selected_contact_index is None:
            return

        contact = self.db.contacts[self.selected_contact_index]
        confirm = messagebox.askyesno(
            "Delete Contact", f"Are you sure you want to delete contact '{contact.name}'?"
        )
        if confirm:
            self.db.delete_contact(self.selected_contact_index)
            self.selected_contact_index = None
            self.show_splash()
            self.refresh_contact_list()
            messagebox.showinfo("Deleted", "Contact was successfully deleted.")


if __name__ == "__main__":
    app = ContactBookApp()
    app.mainloop()
