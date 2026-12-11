"""Generates logo + favicon set from Inter (OFL) glyph outlines. Output: assets/brand/*, favicon files in root."""
import os, io
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
import cairosvg
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FD=ROOT+"/assets/fonts/"
FILES=["inter-latin-wght-normal.woff2","inter-cyrillic-wght-normal.woff2"]
RED="#C8181E"; DARK="#1a1a1a"
def font(w):
    return [instantiateVariableFont(TTFont(FD+n),{"wght":w}) for n in FILES]
def text_path(fonts,txt,size,x,y,track=0):
    out=[];cx=x
    for ch in txt:
        f=next(ft for ft in fonts if ord(ch) in ft.getBestCmap())
        gs=f.getGlyphSet(); cmap=f.getBestCmap(); upm=f['head'].unitsPerEm; s=size/upm
        g=gs[cmap[ord(ch)]]; pen=SVGPathPen(gs)
        g.draw(TransformPen(pen,(s,0,0,-s,cx,y)))
        out.append(pen.getCommands()); cx+=g.width*s+track
    return " ".join(out),cx
f8=font(800); f6=font(600)
def mark(color_bg=RED):
    d,_=text_path(f8,"B",44,0,0)
    return d
# B glyph centered in 64 box
gs=f8[0].getGlyphSet(); cm=f8[0].getBestCmap(); upm=f8[0]["head"].unitsPerEm
bw=gs[cm[ord("B")]].width*44/upm
bd,_=text_path(f8,"B",46,(64-gs[cm[ord("B")]].width*46/upm)/2,47.5)
def mark_svg(x=0,y=0):
    # red rounded tile, white B, dark "foundation" bar cut into bottom
    return (f'<g transform="translate({x} {y})"><rect width="64" height="64" rx="14" fill="{RED}"/>'
            f'<path d="{bd}" fill="#fff"/><rect x="14" y="52" width="36" height="4" rx="2" fill="#fff" opacity=".55"/></g>')
def logo(dark_text):
    n1,x1=text_path(f8,"BO'",40,80,36,-0.6)
    n2,x2=text_path(f8,"store",40,x1,36,-0.6)
    tag,x3=text_path(f6,"СТРОИТЕЛНИ МАТЕРИАЛИ",9.6,81,55,1.9)
    W=int(max(x2,x3))+4
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} 64" width="{W}" height="64" role="img" aria-label="Босстор — строителни материали">'
            f'{mark_svg()}<path d="{n1}" fill="{dark_text}"/><path d="{n2}" fill="{RED}"/><path d="{tag}" fill="{dark_text}" opacity=".7"/></svg>')
os.makedirs(ROOT+"/assets/brand",exist_ok=True)
open(ROOT+"/assets/brand/logo.svg","w").write(logo(DARK))
open(ROOT+"/assets/brand/logo-white.svg","w").write(logo("#ffffff"))
fav=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="{RED}"/><path d="{bd}" fill="#fff"/><rect x="14" y="52" width="36" height="4" rx="2" fill="#fff" opacity=".55"/></svg>'
open(ROOT+"/favicon.svg","w").write(fav)
def png(size,pad=0):
    return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=fav.encode(),output_width=size,output_height=size)))
png(180).save(ROOT+"/apple-touch-icon.png")
png(192).save(ROOT+"/icon-192.png"); png(512).save(ROOT+"/icon-512.png")
png(256).save(ROOT+"/favicon.ico",sizes=[(16,16),(32,32),(48,48)])
print("done")
