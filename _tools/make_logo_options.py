"""Logo concept sheet (not used by the site). Output: logo-options/*.svg + sheet.png"""
import os, io, cairosvg
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FD=ROOT+"/assets/fonts/"
RED="#C8181E"; DK="#1a1a1a"; GR="#6b6b70"
def font(w): return [instantiateVariableFont(TTFont(FD+n),{"wght":w}) for n in ["inter-latin-wght-normal.woff2","inter-cyrillic-wght-normal.woff2"]]
F9,F8,F7,F6=font(900),font(800),font(700),font(600)
def tp(fonts,txt,size,x,y,track=0):
    out=[];cx=x
    for ch in txt:
        f=next(ft for ft in fonts if ord(ch) in ft.getBestCmap())
        gs=f.getGlyphSet();cm=f.getBestCmap();s=size/f['head'].unitsPerEm;g=gs[cm[ord(ch)]];pen=SVGPathPen(gs)
        g.draw(TransformPen(pen,(s,0,0,-s,cx,y)));out.append(pen.getCommands());cx+=g.width*s+track
    return " ".join(out),cx
def wm(x,y,size,c1=DK,c2=RED,fonts=F9,track=-1.5):
    a,xe=tp(fonts,"BO'",size,x,y,track);b,xe2=tp(fonts,"store",size,xe,y,track)
    return f'<path d="{a}" fill="{c1}"/><path d="{b}" fill="{c2}"/>',xe2
def pill(x,y,text="WE WORK",h=22,size=12.5):
    d,xe=tp(F9,text,size,x+11,y+h-6.5,.8)
    return f'<rect x="{x}" y="{y}" width="{xe-x+11}" height="{h}" rx="4" fill="{RED}"/><path d="{d}" fill="#fff"/>',xe+11
def tag(x,y,text="BUILDING MATERIALS",size=13,c=GR,track=2.6):
    d,xe=tp(F7,text,size,x,y,track); return f'<path d="{d}" fill="{c}"/>',xe
def svg(w,h,body,bg=None):
    b=f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ''
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{b}{body}</svg>'
Bd,_=tp(F9,"B",1,0,0)
def Bglyph(size,x,y,fill):
    d,_=tp(F9,"B",size,x,y); return f'<path d="{d}" fill="{fill}"/>',d
V={}
# 1 brick-B tile
d1,_=tp(F9,"B",96,0,0)
bd,_=tp(F9,"B",92,30,112)
mort=''.join(f'<line x1="0" y1="{y}" x2="140" y2="{y}"/>' for y in (55,70,85,100))
w1,xe=wm(150,108,76)
p1,pe=pill(152,128); t1,_=tag(pe+14,144.5,size=12.5)
V[1]=svg(520,160,f'<rect x="10" y="20" width="120" height="120" rx="24" fill="{RED}"/><clipPath id="c"><path d="{bd}"/></clipPath><path d="{bd}" fill="#fff"/><g clip-path="url(#c)" stroke="{RED}" stroke-width="3.6">{mort}</g>{w1}{p1}{t1}')
# 2 roof
w2,xe=wm(20,128,92)
rx0,rx1=24,xe-4
roof=f'<polyline points="{rx0},62 {(rx0+rx1)/2},16 {rx1},62" fill="none" stroke="{RED}" stroke-width="11" stroke-linejoin="round" stroke-linecap="round"/>'
p2,pe=pill(24,146,h=24,size=13); t2,_=tag(pe+16,164,size=13.5)
V[2]=svg(520,186,roof+w2+p2+t2)
# 3 bricks icon
def brick(x,y,w,c): return f'<rect x="{x}" y="{y}" width="{w}" height="26" rx="3" fill="{c}"/>'
bk=''
rows=[(0,[(0,58,RED),(62,58,DK)]),(30,[(0,28,DK),(32,58,RED),(94,26,RED)]),(60,[(0,58,RED),(62,58,RED)]),(90,[(0,28,RED),(32,58,DK),(94,26,DK)])]
for y,bs in rows:
    for x,w,c in bs: bk+=brick(20+x,16+y,w,c)
w3,xe=wm(166,96,78)
t3,_=tag(170,124,size=13.5); p3,_=pill(170,134,h=24,size=13)
V[3]=svg(520,160,f'<clipPath id="k"><rect x="14" y="16" width="156" height="116"/></clipPath><g clip-path="url(#k)">{bk}</g>{w3}{t3}{p3}')
# 4 dark plate
w4,xe=wm(28,84,74,c1="#fff")
p4=f'<clipPath id="pl"><rect x="10" y="10" width="{xe+18-10}" height="120" rx="16"/></clipPath><rect x="10" y="10" width="{xe+18-10}" height="120" rx="16" fill="{DK}"/><g clip-path="url(#pl)"><rect x="10" y="100" width="{xe+18-10}" height="30" fill="{RED}"/></g>'
t4,_=tag(30,121,"BUILDING MATERIALS",size=12.5,c="#fff",track=3.2)
pd,pe4=tp(F9,"WE WORK",12.5,0,0,.8)
pl,_=tp(F9,"WE WORK",12.5,xe+18-24-(pe4),121,.8)
V[4]=svg(int(xe+38),140,p4+w4+t4+f'<path d="{pl}" fill="#fff"/>')
# 5 hex
import math
hx=''.join(f'{70+52*math.cos(math.radians(a+30)):.1f},{80+52*math.sin(math.radians(a+30)):.1f} ' for a in range(0,360,60))
bd5,_=tp(F9,"B",64,0,0)
gs=F9[0].getGlyphSet();bw=gs[F9[0].getBestCmap()[ord("B")]].width*64/2048
bw=gs[F9[0].getBestCmap()[ord("B")]].width*90/2048
bb,_=tp(F9,"B",90,70-bw/2,80+32)
w5,xe=wm(142,98,72)
t5,_=tag(146,126,size=12.5,track=2.8); p5,_=pill(146,136,h=22)
roof5=f'<polyline points="44,55 70,30 96,55" fill="none" stroke="#fff" stroke-width="5" stroke-linejoin="round" stroke-linecap="round" opacity=".0"/>'
V[5]=svg(520,160,f'<polygon points="{hx}" fill="{RED}"/><polygon points="{hx}" fill="none" stroke="{DK}" stroke-width="5" transform="translate(70 80) scale(1.1) translate(-70 -80)" opacity=".0"/><path d="{bb}" fill="#fff"/>{w5}{t5}{p5}')
# 6 circle monogram with house
bb6,_=tp(F9,"B",70,70-gs[F9[0].getBestCmap()[ord("B")]].width*70/2048/2,80+34)
house=f'<polyline points="38,66 70,34 102,66" fill="none" stroke="{RED}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"/>'
w6,xe=wm(142,98,72)
t6,_=tag(146,126,size=12.5,track=2.8); p6,_=pill(146,136,h=22)
V[6]=svg(520,160,f'<circle cx="70" cy="82" r="62" fill="{DK}"/><circle cx="70" cy="82" r="62" fill="none" stroke="{RED}" stroke-width="5"/>{house}<path d="{bb6}" fill="#fff" transform="translate(0 8)"/>{w6}{t6}{p6}')
os.makedirs(ROOT+"/logo-options",exist_ok=True)
names={1:"brick-B",2:"roof",3:"bricks",4:"plate",5:"hex",6:"house-circle"}
for k,v in V.items(): open(f"{ROOT}/logo-options/logo-{k}-{names[k]}.svg","w").write(v)
# sheet
cells=''; W=1120
import re
for i,(k,v) in enumerate(V.items()):
    col,row=i%2,i//2
    inner=re.sub(r'^<svg[^>]*>|</svg>$','',v)
    vb=re.search(r'viewBox="0 0 (\d+) (\d+)"',v); w,h=int(vb.group(1)),int(vb.group(2))
    sc=min(480/w,170/h)
    ox=30+col*560+(500-w*sc)/2; oy=60+row*230+(170-h*sc)/2
    dark = ' fill="#fff"' 
    cells+=f'<text x="{30+col*560}" y="{34+row*230}" font-family="Arial" font-size="15" fill="#888">{k}. {names[k]}</text><g transform="translate({ox} {oy}) scale({sc})">{inner}</g>'
sheet=f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="720" viewBox="0 0 {W} 720"><rect width="{W}" height="720" fill="#fff"/>{cells}</svg>'
cairosvg.svg2png(bytestring=sheet.encode(),write_to=ROOT+"/logo-options/sheet.png")
