"""Social share preview (Open Graph) image: assets/brand/og-image.png, 1200x630. Run: python3 _tools/make_og.py"""
import os, io, cairosvg
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1200, 630
logo = Image.open(io.BytesIO(cairosvg.svg2png(url=ROOT + "/assets/brand/logo.svg", output_width=1020))).convert("RGBA")
bg = Image.new("RGB", (W, H), "#ffffff")
bg.paste(logo, ((W - logo.width) // 2, (H - logo.height) // 2 - 14), logo)
from PIL import ImageDraw
d = ImageDraw.Draw(bg); d.rectangle((0, H - 26, W, H), fill="#C8181E")
bg.save(ROOT + "/assets/brand/og-image.png", optimize=True)
print(os.path.getsize(ROOT + "/assets/brand/og-image.png") // 1024, "KB")
