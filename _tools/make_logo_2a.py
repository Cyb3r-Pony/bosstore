"""Logo 2a + brick wall, colour variants. Output: logo-options/2a-wall-*.svg + sheet3.png"""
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
V={}
V["A-grey-roof"]=logo(GY,DK,RED,[RED,GY,DK,GY,DK,RED,DK,RED,GY,RED,GY,DK,GY,RED,DK])
V["B-red-roof"]=logo(RED,DK,GY,[DK,GY,GY,DK,DK,GY,GY,DK,DK,GY,DK,GY,GY,DK,GY])
V["C-on-black"]=logo(RED,"#ffffff",GY,["#3d3d42",GY,GY,"#3d3d42","#3d3d42",GY,GY,"#3d3d42",GY,"#3d3d42",GY,GY,"#3d3d42"],bg="#1a1a1a",tagc="#b5b5ba")
os.makedirs(ROOT+"/logo-options",exist_ok=True)
for k,v in V.items(): open(f"{ROOT}/logo-options/2a-wall-{k}.svg","w").write(v)
cells='';W=1120
for i,(k,v) in enumerate(V.items()):
    inner=re.sub(r'^<svg[^>]*>|</svg>$','',v);vb=re.search(r'viewBox="0 0 (\d+) (\d+)"',v);w_,h_=int(vb.group(1)),int(vb.group(2))
    sc=min(1000/w_,190/h_);ox=60+(1000-w_*sc)/2;oy=50+i*250
    cells+=f'<text x="30" y="{30+i*250}" font-family="Arial" font-size="15" fill="#888">{k}</text><g transform="translate({ox} {oy}) scale({sc})">{inner}</g>'
sheet=f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="760" viewBox="0 0 {W} 760"><rect width="{W}" height="760" fill="#fff"/>{cells}</svg>'
cairosvg.svg2png(bytestring=sheet.encode(),write_to=ROOT+"/logo-options/sheet3.png")
