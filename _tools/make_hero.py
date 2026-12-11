"""Draws the hero background (vector illustration -> WebP): stacked building materials on a dark site backdrop."""
import os, io, cairosvg
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W,H=1920,900
o=[]
a=o.append
a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
a('<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1c1c1e"/><stop offset="1" stop-color="#2b2b2e"/></linearGradient>'
  '<linearGradient id="glow" x1="1" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#C8181E" stop-opacity=".55"/><stop offset=".55" stop-color="#C8181E" stop-opacity="0"/></linearGradient>'
  '<linearGradient id="floor" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#101011" stop-opacity="0"/><stop offset="1" stop-color="#101011" stop-opacity=".9"/></linearGradient></defs>')
a(f'<rect width="{W}" height="{H}" fill="url(#bg)"/><rect width="{W}" height="{H}" fill="url(#glow)"/>')
# blueprint grid
a('<g stroke="#fff" stroke-opacity=".05" stroke-width="1">')
for x in range(0,W,60): a(f'<line x1="{x}" y1="0" x2="{x}" y2="{H}"/>')
for y in range(0,H,60): a(f'<line x1="0" y1="{y}" x2="{W}" y2="{y}"/>')
a('</g>')
# house frame line art (right)
a('<g fill="none" stroke="#fff" stroke-opacity=".16" stroke-width="3" stroke-linejoin="round">')
bx,by,bw,bh=1130,330,640,380
a(f'<polyline points="{bx},{by+bh} {bx},{by} {bx+bw},{by} {bx+bw},{by+bh}"/>')
a(f'<polyline points="{bx-70},{by+10} {bx+bw/2},{by-190} {bx+bw+70},{by+10}"/>')
a(f'<line x1="{bx+bw/2}" y1="{by-190}" x2="{bx+bw/2}" y2="{by}"/>')
for i in range(1,5):
    t=i/5
    a(f'<line x1="{bx-70+ (bw/2+70)*t}" y1="{by+10-200*t}" x2="{bx+bw/2}" y2="{by}" stroke-opacity=".1"/>')
    a(f'<line x1="{bx+bw+70-(bw/2+70)*t}" y1="{by+10-200*t}" x2="{bx+bw/2}" y2="{by}" stroke-opacity=".1"/>')
a(f'<rect x="{bx+60}" y="{by+70}" width="150" height="130" stroke-opacity=".13"/><rect x="{bx+430}" y="{by+70}" width="150" height="130" stroke-opacity=".13"/>')
a(f'<rect x="{bx+260}" y="{by+150}" width="120" height="{bh-150}" stroke-opacity=".13"/>')
a('</g>')
# scaffold/crane hint
a('<g stroke="#fff" stroke-opacity=".09" stroke-width="3" fill="none"><line x1="1780" y1="0" x2="1780" y2="560"/><line x1="1520" y1="110" x2="1900" y2="110"/><line x1="1780" y1="110" x2="1560" y2="40"/><line x1="1520" y1="110" x2="1520" y2="190"/></g>')
a(f'<rect y="{H-330}" width="{W}" height="330" fill="url(#floor)"/>')
# isometric blocks
import math
def cube(x,y,w,d,h,top,left,right,extra=''):
    # iso: x,y = bottom-front corner; w along right axis, d along left axis
    c,s=0.866,0.5
    A=(x,y); B=(x+w*c,y-w*s); C=(x+w*c-d*c,y-w*s-d*s); D=(x-d*c,y-d*s)
    up=lambda p:(p[0],p[1]-h)
    def pts(*ps): return " ".join(f"{p[0]:.1f},{p[1]:.1f}" for p in ps)
    a(f'<polygon points="{pts(D,A,up(A),up(D))}" fill="{left}"/>')
    a(f'<polygon points="{pts(A,B,up(B),up(A))}" fill="{right}"/>')
    a(f'<polygon points="{pts(up(A),up(B),up(C),up(D))}" fill="{top}"/>')
    return A,B,C,D
def bricks(x,y,w,d,rows,h=26,pal=("#d9d9dc","#9a9a9f","#74747a"),red=False):
    p=("#e2373d","#b3151b","#8c1015") if red else pal
    for r in range(rows):
        cube(x,y-r*h,w,d,h-2,*p)
def pallet(x,y,w,d):
    cube(x,y,w,d,14,"#6b4a2b","#4a3119","#58391f")
def block_stack(x,y,w,d,rows,cols_pal):
    pallet(x,y,w+16,d+16)
    bricks(x+4,y-14,w,d,rows,26,cols_pal)
silver=("#c9c9cd","#8e8e94","#6a6a70"); warm=("#d8c3a6","#a38b69","#7d6849"); dark=("#8a8a90","#5b5b61","#45454a")
# back row (smaller, darker)
block_stack(1120,770,150,100,6,dark); block_stack(1440,770,150,100,5,dark)
# front row
block_stack(1010,880,170,110,5,warm)
block_stack(1290,880,190,120,4,silver)
cube(1460,870,170,110,0,"#000","#000","#000") if False else None
# red-brick pack
pallet(1590,880,200,120); bricks(1596,866,188,110,6,26,red=True)
# bags (cement/mortar) stack left-middle
for r in range(3):
    for c in range(3):
        cube(560+c*86,880-r*30,80,56,28,"#f0f0f2","#c9c9cf","#a9a9b0")
# rolls of insulation
for i in range(4):
    cx=1760+0; 
a('</svg>')
svg="\n".join(o)
png=cairosvg.svg2png(bytestring=svg.encode())
im=Image.open(io.BytesIO(png)).convert("RGB")
os.makedirs(ROOT+"/assets/img",exist_ok=True)
im.save(ROOT+"/assets/img/hero.webp","WEBP",quality=80,method=6)
im.resize((960,450)).save(ROOT+"/assets/img/hero-sm.webp","WEBP",quality=78,method=6)
im.save("/tmp/hero_prev.png")
print(os.path.getsize(ROOT+"/assets/img/hero.webp"))
