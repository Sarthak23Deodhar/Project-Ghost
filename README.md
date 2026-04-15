# Project-Ghost: Secure Storage 👻

**Project-Ghost** is an Image Steganography and Cryptography tool that allows you to hide secret, encrypted messages inside ordinary image files without visibly changing the image itself.

This tool embeds your secret message into the image using steganography, while an additional layer of security is provided by encrypting the message with a custom password using an XOR cipher. 

Project-Ghost provides both a user-friendly Graphical User Interface (GUI) and a quick Command-Line Interface (CLI).

## Features
- **Hide Secret Messages:** Embed text data directly into `.png` or `.jpg` images.
- **Password Protection:** Encrypt your text using a secure XOR cipher before hiding it. 
- **Two Modalities:**
  - Modern, Dark-themed UI built with `customtkinter`.
  - Simple, fast terminal script (`main.py`).
- **Lossless Extraction:** The output is strictly saved in a `.png` format to ensure data integrity during message retrieval.

---

## 🛠️ Requirements & Setup

Before you begin, ensure you have Python installed (version 3.7+ recommended).

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Sarthak23Deodhar/Project-Ghost.git
   cd Project-Ghost
   ```

2. **Install the required packages:**
   ```bash
   pip install customtkinter Pillow
   ```

---

## 🚀 How to Use

### 1. Using the Graphic User Interface (GUI)
The graphical app features a sleek cyberpunk-style dark theme.
```bash
python gui_app.py
```
**To Hide a Message:**
1. Go to the **Hide Message** tab.
2. Select your source image.
3. Type your secret message.
4. Set an encryption password.
5. Click **Generate Ghost Image** and choose where to save the `.png` file.

**To Reveal a Message:**
1. Go to the **Reveal Message** tab.
2. Select the "Ghost" image (the one containing the hidden data).
3. Enter the exact password used for encryption.
4. Click **Extract & Decrypt** to view your hidden message!

### 2. Using the Command Line Interface (CLI)
If you prefer the terminal, `main.py` is configured for quick use:
```bash
python main.py
```
Follow the on-screen prompts to either Hide a message (Sender mode) or Reveal a message (Receiver mode).

## 📂 Project Structure
- `gui_app.py` — The graphical user interface code.
- `main.py` — The terminal-based CLI script.
- `ghostcrypt/` — The core package containing logic for handling image processing and cryptography.
  - `crypto.py` — Handles the XOR cipher encryption & decryption.
  - `processor.py` — The steganography logic for embedding and extracting bits from image pixels.
  - `utils.py` — Utility functions supporting the core tools.

---

## Disclaimer
This project is for educational purposes regarding cryptography and steganography.
