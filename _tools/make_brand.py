"""Generates final logo (header/footer) + favicon set. Run: python3 _tools/make_brand.py"""

import os,re
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"make_logo_options.py")).read()
exec(src[:src.index("# 1 brick-B tile")])
GY="#8d8d93"; GYD="#5e5e63"
def logo(roof,c1,c2,wall,bg=None,pillc=RED,tagc=GR):
    SZ=92;x=24
    a,xa=tp(F9,"BO'",SZ,x,134,-1.5);b,xb=tp(F9,"store",SZ,xa,134,-1.5)
    gap=12;wx=xb+gap;ww=145;x0=18;x1=wx+ww+8;mid=(x0+x1)/2
    slope=48/(mid-x0);cx=x0+62;cy=60-slope*(cx-x0)
    r=(f'<rect x="{cx}" y="{cy-26}" width="17" height="30" fill="{roof}"/>'
       f'<polyline points="{x0},60 {mid},12 {x1},60" fill="none" stroke="{roof}" stroke-width="12" stroke-linejoin="round" stroke-linecap="round"/>')
    U,H,G=34,14,3
    rows=[[U,U,U,U],[15.5,U,U,U,15.5],[U,U,U,U],[15.5,U,U,U,15.5]]
    wl=''
    for ri,row in enumerate(rows):
        xx=wx;y=72+ri*(H+2)
        for ci,w in enumerate(row):
            wl+=f'<rect x="{xx:.1f}" y="{y}" width="{w}" height="{H}" rx="2" fill="{wall[(ri*5+ci)%len(wall)]}"/>';xx+=w+G
    p,pe=pill(24,150,h=24,size=13,);p=p.replace(RED,pillc,1) if pillc!=RED else p
    t,_=tag(pe+16,168,size=13.5,c=tagc)
    W=int(x1+22)
    return svg(W,190,r+f'<path d="{a}" fill="{c1}"/><path d="{b}" fill="{c2}"/>'+wl+p+t,bg)

import io, cairosvg
from PIL import Image
RED_,GY_=RED,GY
def crop(svgtxt):
    m=re.search(r'viewBox="0 0 (\d+) (\d+)"',svgtxt);w=int(m.group(1))
    return svgtxt.replace(m.group(0),f'viewBox="6 4 {w-6} 186"').replace(f'width="{w}" height="190"',f'width="{w-6}" height="186"')
A=crop(logo(RED,DK,GY,[RED,GY,DK,GY,DK,RED,DK,RED,GY,RED,GY,DK,GY,RED,DK]))
W_=crop(logo(RED,"#ffffff",GY,["#3d3d42",GY,GY,"#3d3d42","#3d3d42",GY,GY,"#3d3d42",GY,"#3d3d42",GY,GY,"#3d3d42"],tagc="#b5b5ba"))
open(ROOT+"/assets/brand/logo.svg","w").write(A);open(ROOT+"/assets/brand/logo-white.svg","w").write(W_)
open(ROOT+"/logo-options/final-logo.svg","w").write(A)
# favicon: red tile, white roof + B
gs=F9[0].getGlyphSet();bw=gs[F9[0].getBestCmap()[ord("B")]].width*40/2048
bd,_=tp(F9,"B",40,32-bw/2,54)
fav=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" fill="{RED}"/><polyline points="12,24 32,9 52,24" fill="none" stroke="#fff" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"/><path d="{bd}" fill="#fff"/></svg>'
open(ROOT+"/favicon.svg","w").write(fav)
def png(n): return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=fav.encode(),output_width=n,output_height=n)))
png(180).save(ROOT+"/apple-touch-icon.png");png(192).save(ROOT+"/icon-192.png");png(512).save(ROOT+"/icon-512.png");png(256).save(ROOT+"/favicon.ico",sizes=[(16,16),(32,32),(48,48)])
cairosvg.svg2png(bytestring=A.encode(),write_to=ROOT+"/logo-options/final-prev.png",output_height=300,background_color="#ffffff")
cairosvg.svg2png(bytestring=W_.encode(),write_to=ROOT+"/logo-options/final-prev-dark.png",output_height=300,background_color="#1a1a1a")
cairosvg.svg2png(bytestring=fav.encode(),write_to=ROOT+"/logo-options/fav-prev.png",output_width=256)
print(re.search(r'viewBox="[^"]*"',A).group(0))
