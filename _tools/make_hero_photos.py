"""Builds the hero slideshow images (assets/img/hero-N.webp + hero-N-sm.webp) from the Pexels photos.
Usage: python3 _tools/make_hero_photos.py <dir with the original jpgs>
Order of slides: brick wall, roof tiles, cement bags, paint roller, steel beams, concrete blocks."""
import os, sys
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = sys.argv[1]
# (file, focus x, focus y) — focus = which part of the photo stays visible when cropped to 16:9
SLIDES = [("pexels-alesiakozik-7916108.jpg", .5, .5), ("pexels-vasily-kleymenov-137433939-19603110.jpg", .5, .6),
          ("pexels-aksakal-29817952.jpg", .5, .62),
          ("pexels-kseniachernaya-5691630.jpg", .5, .5), ("pexels-michael-orshan-2159363670-36003986.jpg", .5, .55),
          ("pexels-peter-dyllong-2158803154-36386830.jpg", .5, .5)]
def crop(im, ratio, fx, fy):
    w, h = im.size
    if w / h > ratio: nw, nh = int(h * ratio), h
    else: nw, nh = w, int(w / ratio)
    x = int((w - nw) * fx); y = int((h - nh) * fy)
    return im.crop((x, y, x + nw, y + nh))
os.makedirs(ROOT + "/assets/img", exist_ok=True)
for i, (f, fx, fy) in enumerate(SLIDES, 1):
    im = Image.open(os.path.join(SRC, f)).convert("RGB")
    big = crop(im, 16 / 9, fx, fy).resize((1600, 900) if i == 1 else (1920, 1080), Image.LANCZOS)
    big.save(f"{ROOT}/assets/img/hero-{i}.webp", "WEBP", quality=(40 if i == 1 else 66), method=6)
    sm = crop(im, 3 / 2, fx, fy).resize((960, 640), Image.LANCZOS)
    sm.save(f"{ROOT}/assets/img/hero-{i}-sm.webp", "WEBP", quality=(46 if i == 1 else 64), method=6)
    print(i, os.path.getsize(f"{ROOT}/assets/img/hero-{i}.webp") // 1024, "KB /", os.path.getsize(f"{ROOT}/assets/img/hero-{i}-sm.webp") // 1024, "KB")
