import os
try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    print("Pillow required to generate icons.")
    exit(1)

ICONS = {
    "open_palm": "✋",
    "fist": "✊",
    "swipe_right": "👉",
    "swipe_left": "👈",
    "two_fingers_up": "✌",
    "three_fingers_up": "🖐",
    "pinch": "🤏",
    "thumbs_up": "👍",
    "point": "☝",
    "wave": "👋",
    "okay": "👌"
}

assets_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "icons")
os.makedirs(assets_dir, exist_ok=True)

try:
    font = ImageFont.truetype("C:/Windows/Fonts/seguiemj.ttf", 60)
except BaseException:
    try:
        font = ImageFont.truetype("seguiemj.ttf", 60)
    except BaseException:
        print("Emoji font not found!")
        exit(1)

for name, char in ICONS.items():
    img = Image.new("RGB", (80, 80), (0, 0, 0))
    draw = ImageDraw.Draw(img)
    # Draw white silhouette
    draw.text((10, 5), char, font=font, fill=(255, 255, 255), embedded_color=False)
    
    path = os.path.join(assets_dir, f"{name}.png")
    img.save(path)
    print(f"Saved {path}")
