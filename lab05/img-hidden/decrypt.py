import sys
from PIL import Image


def decode_image(encoded_image_path):
    img = Image.open(encoded_image_path).convert('RGB')
    width, height = img.size
    binary_message = ""
    end_marker = '1111111111111110'

    for row in range(height):
        for col in range(width):
            pixel = img.getpixel((col, row))
            for color_channel in range(3):
                binary_message += format(pixel[color_channel], '08b')[-1]
                if binary_message.endswith(end_marker):
                    binary_message = binary_message[:-len(end_marker)]
                    message = ""
                    for i in range(0, len(binary_message), 8):
                        message += chr(int(binary_message[i:i+8], 2))
                    return message

    message = ""
    for i in range(0, len(binary_message), 8):
        byte = binary_message[i:i+8]
        if len(byte) == 8:
            char = chr(int(byte, 2))
            if char == '\0':
                break
            message += char
    return message


def main():
    if len(sys.argv) != 2:
        print("Usage: python decrypt.py <encoded_image_path>")
        return
    encoded_image_path = sys.argv[1]
    decoded_message = decode_image(encoded_image_path)
    print("Decoded message:", decoded_message)


if __name__ == "__main__":
    main()