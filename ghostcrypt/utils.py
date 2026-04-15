def msg_to_bin(msg):
    """Converts a string message to a 8-bit binary string."""
    return ''.join([format(ord(i), "08b") for i in msg])

def bin_to_msg(bin_data):
    """Converts binary data back into a readable string."""
    words = [bin_data[i:i+8] for i in range(0, len(bin_data), 8)]
    return ''.join([chr(int(word, 2)) for word in words])