# Project-Ghost: Secure Storage 👻

**Project-Ghost** is an image steganography and authenticated encryption tool that lets you hide secret messages inside ordinary PNG images without visibly altering them.

Before embedding into pixel LSBs, your message is encrypted with **AES-256-GCM** using a key derived from your password via **scrypt** (`n=2^15, r=8, p=1`), providing both confidentiality and tamper detection. Project-Ghost offers both a **desktop GUI** (`gui_app.py`) and a **CLI** (`main.py`).

## Features
- **Authenticated Encryption (v2):** Encrypts messages with **AES-256-GCM + scrypt** (`GHOST2:` payload format with random 16-byte salt and 12-byte nonce) — wrong passwords and tampered pixels are detected and rejected.
- **Legacy Compatibility:** Images created with the older XOR format can still be decrypted *(with a deprecation warning)* so existing data isn't stranded.
- **LSB Steganography:** Embeds the encrypted payload into the red channel's least significant bit and saves lossless `.png` output.
- **Two Interfaces:** Dark-themed `customtkinter` GUI (`gui_app.py`) and quick terminal CLI (`main.py`).

> [!WARNING]
> **Lossy compression destroys hidden data.** Always share output images as **uncompressed `.png` files** (e.g., as a file/document attachment). Converting to `.jpg` or sending through messaging apps that recompress images (such as WhatsApp) will corrupt or wipe the hidden payload.

---

## 🛠️ Requirements & Setup

Requires **Python 3.9+**.

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Sarthak23Deodhar/Project-Ghost.git
   cd Project-Ghost
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

---

## 🚀 How to Use

### 1. Graphical User Interface (GUI)
```bash
python gui_app.py
```

**Hide a Message:**
1. Open the **Hide Message** tab.
2. Select a source image (`.png` or `.jpg`).
3. Enter your secret message and a strong password.
4. Click **Generate Ghost Image** and save the output as `.png`.

**Reveal a Message:**
1. Open the **Reveal Message** tab.
2. Select the generated `.png` Ghost image.
3. Enter the password and click **Extract & Decrypt**.

### 2. Command-Line Interface (CLI)
```bash
python main.py
```
Follow the prompts to hide or reveal a message.

---

## 🔐 Cryptographic Design & Limitations

| Parameter | Value |
|---|---|
| **Cipher** | AES-256-GCM (authenticated encryption, 128-bit tag) |
| **KDF** | scrypt (`n=32768, r=8, p=1`, 32-byte key) |
| **Salt / Nonce** | Random 16-byte salt, random 12-byte nonce per message |
| **Payload format** | `GHOST2:` + Base64(`salt \|\| nonce \|\| ciphertext+tag`) |

**Known limitations (educational project):**
- Uses sequential red-channel LSB embedding, which is detectable by statistical steganalysis — do not rely on it for covert resistance against sophisticated adversaries.
- Has not undergone an independent security audit.
- Legacy XOR payloads (without the `GHOST2:` prefix) are **not** cryptographically secure; re-hide them to upgrade to AES-256-GCM.

---

## 📂 Project Structure
- `gui_app.py` — `customtkinter` desktop interface.
- `main.py` — Interactive CLI script.
- `requirements.txt` — Python dependencies (`customtkinter`, `Pillow`, `cryptography`).
- `ghostcrypt/`
  - `crypto.py` — AES-256-GCM + scrypt encryption/decryption (with legacy XOR read fallback).
  - `processor.py` — Red-channel LSB image embedding and extraction.
  - `utils.py` — String ↔ binary conversion helpers.

---

## Disclaimer & License

This project is intended for educational use and authorised security research. Licensed under the [MIT License](LICENSE).
