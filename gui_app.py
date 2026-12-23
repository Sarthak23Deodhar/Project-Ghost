import customtkinter as ctk
from tkinter import filedialog
from PIL import Image
import os
import threading
import time
from ghostcrypt.processor import hide_data, reveal_data
from ghostcrypt.crypto import DecryptionError, TOKEN_PREFIX, decrypt, encrypt

# Appearance Settings
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class GhostApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("PROJECT GHOST: Secure Storage")
        self.geometry("750x700")
        self.resizable(False, False)

        # Main Header
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.pack(pady=(20, 10))
        self.logo_label = ctk.CTkLabel(self.header_frame, text="PROJECT GHOST", 
                                       font=ctk.CTkFont(family="Courier New", size=32, weight="bold"),
                                       text_color="#00FFFF") # Cyan Cyberpunk theme
        self.logo_label.pack()
        self.sub_label = ctk.CTkLabel(self.header_frame, text="Steganography & Cryptography Dashboard", font=("Arial", 14))
        self.sub_label.pack()

        # Create Tabview
        self.tabview = ctk.CTkTabview(self, width=680, height=520, corner_radius=15)
        self.tabview.pack(padx=20, pady=10)
        
        self.tabview.add("Hide Message")
        self.tabview.add("Reveal Message")

        # Global variables for image caching
        self.hide_img_preview = None
        self.rev_img_preview = None

        self.setup_hide_tab()
        self.setup_reveal_tab()

        # Toast notification system
        self.toast_frame = ctk.CTkFrame(self, height=40, corner_radius=10)
        self.toast_label = ctk.CTkLabel(self.toast_frame, text="", font=("Arial", 14, "bold"))
        self.toast_label.pack(padx=20, pady=10)

    def show_toast(self, message, m_type="info"):
        color = "#00FFFF" if m_type == "info" else ("#00FF00" if m_type == "success" else "#FF0000")
        self.toast_label.configure(text=message, text_color=color)
        self.toast_frame.place(relx=0.5, rely=0.92, anchor="center")
        self.toast_frame.tkraise()
        # Hide the toast after 4 seconds
        self.after(4000, lambda: self.toast_frame.place_forget())

    def setup_hide_tab(self):
        tab = self.tabview.tab("Hide Message")
        
        # Left Panel (Inputs)
        left_frame = ctk.CTkFrame(tab, fg_color="transparent")
        left_frame.place(relx=0.05, rely=0.05, relwidth=0.45, relheight=0.9)

        # Right Panel (Preview)
        self.right_hide_frame = ctk.CTkFrame(tab, corner_radius=10)
        self.right_hide_frame.place(relx=0.55, rely=0.05, relwidth=0.4, relheight=0.55)
        
        self.hide_thumb_label = ctk.CTkLabel(self.right_hide_frame, text="No Image Selected")
        self.hide_thumb_label.pack(expand=True)

        # UI Elements for Hiding
        ctk.CTkLabel(left_frame, text="Step 1: Source Image", font=("Arial", 14, "bold")).pack(anchor="w", pady=(10, 5))
        self.hide_file_btn = ctk.CTkButton(left_frame, text="Browse Image", command=self.browse_hide, fg_color="#1f538d")
        self.hide_file_btn.pack(fill="x", pady=5)
        self.hide_file_path = ctk.CTkLabel(left_frame, text="...", text_color="gray", wraplength=250)
        self.hide_file_path.pack(anchor="w", pady=(0, 15))

        ctk.CTkLabel(left_frame, text="Step 2: Secret Message", font=("Arial", 14, "bold")).pack(anchor="w", pady=5)
        self.msg_entry = ctk.CTkEntry(left_frame, width=300, placeholder_text="Type your secret...")
        self.msg_entry.pack(fill="x", pady=5)

        ctk.CTkLabel(left_frame, text="Step 3: Encryption Password", font=("Arial", 14, "bold")).pack(anchor="w", pady=(15, 5))
        self.pass_entry = ctk.CTkEntry(left_frame, width=300, show="*", placeholder_text="Set a strong password")
        self.pass_entry.pack(fill="x", pady=5)

        # Progress bar
        self.hide_progress = ctk.CTkProgressBar(left_frame, mode="indeterminate", progress_color="#00FFFF")
        self.hide_progress.pack(fill="x", pady=(20, 10))
        self.hide_progress.set(0)
        
        self.hide_btn = ctk.CTkButton(left_frame, text="Generate Ghost Image", 
                                      fg_color="#006400", hover_color="#004d00", font=("Arial", 15, "bold"),
                                      height=40, command=self.start_hide_thread)
        self.hide_btn.pack(fill="x", pady=10)

    def setup_reveal_tab(self):
        tab = self.tabview.tab("Reveal Message")
        
        # Top Panel (Inputs)
        top_frame = ctk.CTkFrame(tab, fg_color="transparent")
        top_frame.place(relx=0.05, rely=0.05, relwidth=0.9, relheight=0.45)

        # Bottom Panel (Result)
        self.bottom_rev_frame = ctk.CTkFrame(tab, corner_radius=10)
        self.bottom_rev_frame.place(relx=0.05, rely=0.55, relwidth=0.9, relheight=0.4)
        
        self.rev_thumb_label = ctk.CTkLabel(top_frame, text="Thumbnail", width=150, height=150, fg_color="gray20", corner_radius=10)
        self.rev_thumb_label.place(relx=0.7, rely=0.0)

        ctk.CTkLabel(top_frame, text="1. Select Encrypted Image", font=("Arial", 14, "bold")).place(relx=0, rely=0.0)
        self.rev_file_btn = ctk.CTkButton(top_frame, text="Browse Image", command=self.browse_reveal, width=200)
        self.rev_file_btn.place(relx=0, rely=0.15)
        self.rev_file_path = ctk.CTkLabel(top_frame, text="...", text_color="gray", wraplength=350)
        self.rev_file_path.place(relx=0, rely=0.3)

        ctk.CTkLabel(top_frame, text="2. Decryption Password", font=("Arial", 14, "bold")).place(relx=0, rely=0.5)
        self.rev_pass_entry = ctk.CTkEntry(top_frame, width=350, show="*", placeholder_text="Enter password to decode")
        self.rev_pass_entry.place(relx=0, rely=0.65)

        self.rev_progress = ctk.CTkProgressBar(top_frame, mode="indeterminate", progress_color="#FF0000", width=350)
        self.rev_progress.place(relx=0, rely=0.85)
        self.rev_progress.set(0)

        self.rev_btn = ctk.CTkButton(self.bottom_rev_frame, text="Extract & Decrypt", 
                                     fg_color="#8B0000", hover_color="#660000", font=("Arial", 14, "bold"),
                                     command=self.start_rev_thread)
        self.rev_btn.pack(pady=15)

        self.result_textbox = ctk.CTkTextbox(self.bottom_rev_frame, width=550, height=120, font=("Arial", 14), text_color="#00FF00")
        self.result_textbox.pack(padx=10, pady=(0, 10))
        self.result_textbox.insert("0.0", "Decrypted message will appear here...")
        self.result_textbox.configure(state="disabled")

    # --- Logic & Animation Functions ---

    def browse_hide(self):
        file = filedialog.askopenfilename(filetypes=[("Image files", "*.png *.jpg *.jpeg")])
        if file:
            self.hide_file_path.configure(text=file)
            self.update_thumbnail(file, self.hide_thumb_label, 200)

    def browse_reveal(self):
        file = filedialog.askopenfilename(filetypes=[("Image files", "*.png")])
        if file:
            self.rev_file_path.configure(text=file)
            self.update_thumbnail(file, self.rev_thumb_label, 150)

    def update_thumbnail(self, path, label_widget, size):
        try:
            img = Image.open(path)
            img.thumbnail((size, size))
            ctk_img = ctk.CTkImage(light_image=img, dark_image=img, size=img.size)
            label_widget.configure(image=ctk_img, text="")
            label_widget.image = ctk_img
        except Exception as e:
            self.show_toast(f"Failed to load preview: {str(e)[:20]}", "error")

    def start_hide_thread(self):
        threading.Thread(target=self.process_hide, daemon=True).start()

    def process_hide(self):
        source = self.hide_file_path.cget("text")
        msg = self.msg_entry.get()
        pw = self.pass_entry.get()

        if source == "..." or not msg or not pw:
            self.show_toast("Please fill all fields first!", "error")
            return

        output = filedialog.asksaveasfilename(defaultextension=".png")
        if not output:
            return

        self.hide_btn.configure(state="disabled")
        self.hide_progress.start()
        
        # Fake processing time to make animation visible and feel "intensive"
        time.sleep(1.5)

        try:
            encrypted = encrypt(msg, pw)
            success = hide_data(source, encrypted, output)
            if success:
                self.show_toast("GHOST IMAGE GENERATED SUCCESSFULLY", "success")
                self.msg_entry.delete(0, 'end')
                self.pass_entry.delete(0, 'end')
            else:
                self.show_toast("Failed to embed data", "error")
        except Exception as e:
            self.show_toast(f"Error: {str(e)[:30]}", "error")
        finally:
            self.hide_progress.stop()
            self.hide_btn.configure(state="normal")

    def start_rev_thread(self):
        threading.Thread(target=self.process_reveal, daemon=True).start()

    def process_reveal(self):
        source = self.rev_file_path.cget("text")
        pw = self.rev_pass_entry.get()

        if source == "..." or not pw:
            self.show_toast("Select a file and enter password!", "error")
            return

        self.rev_btn.configure(state="disabled")
        self.result_textbox.configure(state="normal")
        self.result_textbox.delete("0.0", "end")
        self.rev_progress.start()

        time.sleep(1.5)

        try:
            raw = reveal_data(source)
            if raw:
                is_legacy = not raw.startswith(TOKEN_PREFIX)
                decrypted = decrypt(raw, pw)
                if is_legacy:
                    self.result_textbox.insert("0.0", f"[LEGACY XOR WARNING: re-hide to upgrade to AES-256-GCM]\n\n{decrypted}")
                    self.show_toast("DECODED (LEGACY XOR)", "info")
                else:
                    self.result_textbox.insert("0.0", decrypted)
                    self.show_toast("DECRYPTION SUCCESSFUL", "success")
            else:
                self.result_textbox.insert("0.0", "[NO MESSAGE FOUND OR CORRUPTED]")
                self.show_toast("No hidden message found!", "error")
        except DecryptionError as e:
            self.result_textbox.insert("0.0", f"[DECRYPTION FAILED]\n{str(e)}")
            self.show_toast("Wrong password or tampered image", "error")
        except Exception as e:
            self.result_textbox.insert("0.0", f"CRITICAL ERROR:\n{str(e)}")
            self.show_toast("Decryption Error", "error")
        finally:
            self.result_textbox.configure(state="disabled")
            self.rev_progress.stop()
            self.rev_btn.configure(state="normal")

if __name__ == "__main__":
    app = GhostApp()
    app.mainloop()