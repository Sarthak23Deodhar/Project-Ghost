import os
from ghostcrypt.processor import hide_data, reveal_data
from ghostcrypt.crypto import DecryptionError, TOKEN_PREFIX, decrypt, encrypt


def menu():
    print("\n" + "="*35)
    print("  PROJECT GHOST: SECURE STORAGE  ")
    print("="*35)
    print("1. Hide Message (Sender)")
    print("2. Reveal Message (Receiver)")
    print("3. Exit")
    return input("\nSelect an option: ")


while True:
    choice = menu()

    if choice == '1':
        img_input = input("Enter source image name (e.g., input.png): ")
        if not os.path.exists(img_input):
            print(f"Error: '{img_input}' not found!")
            continue

        msg = input("Enter secret message: ")
        pw = input("Set a decryption password: ")
        if not pw:
            print("Error: Password cannot be empty.")
            continue

        output_name = input("Enter name for the new secret image: ")
        if not output_name.lower().endswith('.png'):
            output_name += ".png"

        # Step 1: Encrypt (AES-256-GCM + scrypt) -> Step 2: Hide (LSB)
        encrypted = encrypt(msg, pw)
        hide_data(img_input, encrypted, output_name)

        print("\n[OK] Message encrypted (AES-256-GCM) and hidden successfully!")
        print(f"[OK] Secret image saved as: {output_name}")

    elif choice == '2':
        img_input = input("Enter image to decode: ")
        if not os.path.exists(img_input):
            print(f"Error: '{img_input}' not found!")
            continue

        pw = input("Enter the password: ")

        # Step 1: Extract -> Step 2: Decrypt
        raw_data = reveal_data(img_input)
        if raw_data:
            is_legacy = not raw_data.startswith(TOKEN_PREFIX)
            try:
                decrypted = decrypt(raw_data, pw)
                print("\n" + "-"*20)
                if is_legacy:
                    print("[WARN] Decoded legacy XOR payload. Consider re-hiding with AES-256-GCM.")
                print(f"DECODED MESSAGE: {decrypted}")
                print("-"*20)
            except DecryptionError as exc:
                print(f"\n[X] {exc}")
        else:
            print("\n[X] No hidden message found in this image.")

    elif choice == '3':
        print("Exiting Project Ghost. Stay stealthy!")
        break
