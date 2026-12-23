"""Authenticated encryption helpers for Project-Ghost.

Format for encrypted payloads (v2):
    "GHOST2:" + base64(salt[16] || nonce[12] || AES-256-GCM ciphertext+tag)

Key derivation uses scrypt (n=2**15, r=8, p=1, length=32).
Legacy XOR-encrypted payloads (without the "GHOST2:" prefix) remain readable
for backwards compatibility, with a deprecation warning.
"""

from __future__ import annotations

import base64
import binascii
import os
import warnings

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

TOKEN_PREFIX = "GHOST2:"
SALT_LEN = 16
NONCE_LEN = 12
KEY_LEN = 32
TAG_LEN = 16
SCRYPT_N = 2**15
SCRYPT_R = 8
SCRYPT_P = 1


class DecryptionError(ValueError):
    """Raised when decryption fails due to a wrong password or tampered payload."""


def _derive_key(password: str, salt: bytes) -> bytes:
    kdf = Scrypt(
        salt=salt,
        length=KEY_LEN,
        n=SCRYPT_N,
        r=SCRYPT_R,
        p=SCRYPT_P,
    )
    return kdf.derive(password.encode("utf-8"))


def _legacy_xor_decrypt(text: str, key: str) -> str:
    """Legacy repeating-key XOR cipher kept ONLY for reading old images."""
    if not key:
        raise DecryptionError("Password cannot be empty.")
    result = []
    for i, char in enumerate(text):
        key_char = key[i % len(key)]
        result.append(chr(ord(char) ^ ord(key_char)))
    return "".join(result)


def XOR_cipher(text: str, key: str) -> str:
    """Deprecated alias for legacy XOR compatibility. Use encrypt()/decrypt()."""
    warnings.warn(
        "XOR_cipher is cryptographically insecure and deprecated; "
        "use encrypt() and decrypt() (AES-256-GCM + scrypt) instead.",
        DeprecationWarning,
        stacklevel=2,
    )
    return _legacy_xor_decrypt(text, key)


def encrypt(text: str, password: str) -> str:
    """Encrypt a UTF-8 string with AES-256-GCM using a scrypt-derived key."""
    if not password:
        raise ValueError("Password cannot be empty.")
    salt = os.urandom(SALT_LEN)
    nonce = os.urandom(NONCE_LEN)
    key = _derive_key(password, salt)
    aesgcm = AESGCM(key)
    ciphertext = aesgcm.encrypt(nonce, text.encode("utf-8"), None)
    blob = salt + nonce + ciphertext
    encoded = base64.b64encode(blob).decode("ascii")
    return f"{TOKEN_PREFIX}{encoded}"


def decrypt(token: str, password: str) -> str:
    """Decrypt a GHOST2 AES-256-GCM token, or fall back to legacy XOR."""
    if not password:
        raise DecryptionError("Password cannot be empty.")

    if not token.startswith(TOKEN_PREFIX):
        warnings.warn(
            "Decrypting a legacy XOR-encrypted payload. Re-hide this message "
            "to protect it with AES-256-GCM.",
            DeprecationWarning,
            stacklevel=2,
        )
        return _legacy_xor_decrypt(token, password)

    encoded = token[len(TOKEN_PREFIX):]
    try:
        blob = base64.b64decode(encoded.encode("ascii"), validate=True)
    except (UnicodeEncodeError, binascii.Error) as exc:
        raise DecryptionError("Wrong password or tampered/corrupted image.") from exc

    if len(blob) < SALT_LEN + NONCE_LEN + TAG_LEN:
        raise DecryptionError("Wrong password or tampered/corrupted image.")

    salt = blob[:SALT_LEN]
    nonce = blob[SALT_LEN:SALT_LEN + NONCE_LEN]
    ciphertext = blob[SALT_LEN + NONCE_LEN:]

    try:
        key = _derive_key(password, salt)
        aesgcm = AESGCM(key)
        plaintext = aesgcm.decrypt(nonce, ciphertext, None)
        return plaintext.decode("utf-8")
    except (InvalidTag, UnicodeDecodeError) as exc:
        raise DecryptionError("Wrong password or tampered/corrupted image.") from exc
