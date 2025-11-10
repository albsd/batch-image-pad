import os
import json
from PIL import Image

# TO DO: EXTEND FROM RATIO ONLY + CLI

Image.MAX_IMAGE_PIXELS = 500_000_000
MAX_DIMENSION = 10000

def load_config(config_path="config.json"):
    with open(config_path, "r") as f:
        return json.load(f)

def hex_to_rgb(hex_color):
    hex_color = hex_color.lstrip("#")
    if len(hex_color) != 6:
        raise ValueError("HEX color must be 6 digits (e.g. #FFFFFF)")
    r = int(hex_color[0:2], 16)
    g = int(hex_color[2:4], 16)
    b = int(hex_color[4:6], 16)
    return (r, g, b)

def pad_to_aspect_ratio(image_path, output_path, target_ratio, padding_color):
    with Image.open(image_path) as img:
        img = img.convert("RGBA")
        w, h = img.size

        if w > MAX_DIMENSION or h > MAX_DIMENSION:
            scale = min(MAX_DIMENSION / w, MAX_DIMENSION / h)
            new_w = int(w * scale)
            new_h = int(h * scale)
            img = img.resize((new_w, new_h), Image.LANCZOS)
            w, h = img.size

        img_ratio = w / h

        if img_ratio > target_ratio:
            canvas_w = w
            canvas_h = int(w / target_ratio)
        else:
            canvas_w = int(h * target_ratio)
            canvas_h = h

        new_img = Image.new("RGBA", (canvas_w, canvas_h), padding_color)

        offset_x = (canvas_w - w) // 2
        offset_y = (canvas_h - h) // 2
        new_img.paste(img, (offset_x, offset_y))

        new_img.save(output_path)

def batch_pad_images(config):
    input_folder = config["input_folder"]
    output_folder = config["output_folder"]
    os.makedirs(output_folder, exist_ok=True)

    target_width = config.get("target_width")
    target_height = config.get("target_height")
    target_ratio = target_width / target_height

    hex_color = config.get("padding_color", "#FFFFFF")
    alpha = int(config.get("alpha", 1) * 255)
    padding_color = hex_to_rgb(hex_color) + (alpha,)

    for filename in os.listdir(input_folder):
        if filename.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
            input_path = os.path.join(input_folder, filename)
            output_path = os.path.join(output_folder, os.path.splitext(filename)[0] + ".png")
            pad_to_aspect_ratio(input_path, output_path, target_ratio, padding_color)
            print(f"Padded: {filename}")

    print("Finished")

if __name__ == "__main__":
    config = load_config()
    batch_pad_images(config)
