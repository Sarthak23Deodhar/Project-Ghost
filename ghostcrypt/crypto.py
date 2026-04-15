def XOR_cipher(text, key):
    """Applying XOR twice with the same key returns the original text."""
    result = ""
    for i in range(len(text)):
        char = text[i]
        key_char = key[i % len(key)]
        result += chr(ord(char) ^ ord(key_char))
    return result