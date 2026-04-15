from PIL import Image
from .utils import msg_to_bin, bin_to_msg

def hide_data(img_path, secret_msg, output_path):
    img = Image.open(img_path).convert('RGB')
    binary_msg = msg_to_bin(secret_msg) + '1111111111111110' # Marker
    pixels = img.load()
    
    idx = 0
    width, height = img.size
    for y in range(height):
        for x in range(width):
            if idx < len(binary_msg):
                r, g, b = pixels[x, y]
                # Modify Red channel's Last Significant Bit
                new_r = (r & ~1) | int(binary_msg[idx])
                pixels[x, y] = (new_r, g, b)
                idx += 1
    
    img.save(output_path)
    return True

def reveal_data(img_path):
    img = Image.open(img_path).convert('RGB')
    pixels = img.load()
    binary_msg = ""
    
    for y in range(img.size[1]):
        for x in range(img.size[0]):
            r, g, b = pixels[x, y]
            binary_msg += str(r & 1)
            
            # Look for the stop marker
            if binary_msg.endswith('1111111111111110'):
                return bin_to_msg(binary_msg[:-16])
    return None