"""Second concept sheet: variations of roof (2) and bricks (3). Output: logo-options/set2-*.svg + sheet2.png"""
import os,re
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"make_logo_options.py")).read()
exec(src[:src.index("# 1 brick-B tile")])   # helpers only
V={}
# 2a: roof with chimney, solid roof wedge
w,xe=wm(24,134,92)
x0,x1=20,xe+4
mid=(x0+x1)/2;slope=50/(mid-x0)
cx=x0+62;cy=64-slope*(cx-x0)
roof=(f'<rect x="{cx}" y="{cy-26}" width="17" height="{26+4}" fill="{RED}"/>'
      f'<polyline points="{x0},66 {mid},16 {x1},66" fill="none" stroke="{RED}" stroke-width="12" stroke-linejoin="round" stroke-linecap="round"/>')
p,pe=pill(24,150,h=24,size=13);t,_=tag(pe+16,168,size=13.5)
V["2a-roof-chimney"]=svg(520,190,roof+w+p+t)
# 2b: apostrophe = little house roof
a,xa=tp(F9,"BO",92,24,128,-1.5)
roofA=f'<polyline points="{xa+8},58 {xa+26},38 {xa+44},58" fill="none" stroke="{RED}" stroke-width="11" stroke-linejoin="round" stroke-linecap="round"/>'
b,xb=tp(F9,"store",92,xa+54,128,-1.5)
p,pe=pill(26,146,h=24,size=13);t,_=tag(pe+16,164,size=13.5)
V["2b-roof-apostrophe"]=svg(520,186,f'<path d="{a}" fill="{DK}"/>{roofA}<path d="{b}" fill="{RED}"/>'+p+t)
# 2c: house badge with B
gs=F9[0].getGlyphSet();bw=gs[F9[0].getBestCmap()[ord("B")]].width*66/2048
bb,_=tp(F9,"B",66,70-bw/2,112)
house=f'<polygon points="70,12 128,56 128,140 12,140 12,56" fill="{RED}"/><polyline points="22,62 70,24 118,62" fill="none" stroke="#fff" stroke-width="6" stroke-linejoin="round" stroke-linecap="round"/>'
w2,_=wm(150,100,76);p,pe=pill(152,116,h=22);t,_=tag(pe+14,132,size=12.5)
V["2c-house-badge"]=svg(520,156,house+f'<path d="{bb}" fill="#fff"/>'+w2+p+t)
# 3a: B pixel-built from bricks
cells=["1111","1001","1110","1001","1111"]
bk=''
for r,row in enumerate(cells):
    for c,ch in enumerate(row):
        if ch=="1":
            col=DK if (r,c) in ((0,0),(4,3),(2,2)) else RED
            bk+=f'<rect x="{18+c*34}" y="{16+r*26}" width="30" height="22" rx="3" fill="{col}"/>'
w3,_=wm(170,92,78);t,_=tag(174,120,size=13.5);p,_=pill(174,130,h=24,size=13)
V["3a-brick-B"]=svg(520,156,bk+w3+t+p)
# 3b: wordmark + brick course underline with WE WORK inside
w4,xe=wm(24,96,92)
bx=24;y=116;bricks='';cols=[RED,DK,RED,DK,RED,DK,RED,DK,RED,DK,RED,DK]
widths=[]
tot=xe-24;n=5;bw_=(tot-(n-1)*5)/n
for i in range(n):
    bricks+=f'<rect x="{bx+i*(bw_+5)}" y="{y}" width="{bw_}" height="26" rx="3" fill="{DK if i%2==0 else RED}"/>'
wwd,we=tp(F9,"WE WORK",12,0,0,.8)
wwd,we=tp(F9,"WE WORK",12,bx+(bw_+5)+(bw_-we)/2,y+17.5,.8)
t1,_=tag(bx+3,160,size=13.5)
V["3b-brick-course"]=svg(520,176,w4+bricks+f'<path d="{wwd}" fill="#fff"/>'+t1)
# 3c: bricks forming a roof triangle
rows=[1,2,3,4];bk=''
bwid,bh,g=36,22,4
for r,n in enumerate(rows):
    tot=n*bwid+(n-1)*g;x0=82-tot/2
    for i in range(n):
        col=DK if r==0 else RED
        bk+=f'<rect x="{x0+i*(bwid+g)}" y="{20+r*(bh+g)}" width="{bwid}" height="{bh}" rx="3" fill="{col}"/>'
w5,_=wm(176,92,78);t,_=tag(180,120,size=13.5);p,_=pill(180,130,h=24,size=13)
V["3c-brick-roof"]=svg(520,156,bk+w5+t+p)
os.makedirs(ROOT+"/logo-options",exist_ok=True)
for k,v in V.items(): open(f"{ROOT}/logo-options/set2-{k}.svg","w").write(v)
cells='';W=1120
order=["2a-roof-chimney","3a-brick-B","2b-roof-apostrophe","3b-brick-course","2c-house-badge","3c-brick-roof"]
for i,k in enumerate(order):
    v=V[k];col,row=i%2,i//2
    inner=re.sub(r'^<svg[^>]*>|</svg>$','',v);vb=re.search(r'viewBox="0 0 (\d+) (\d+)"',v);w_,h_=int(vb.group(1)),int(vb.group(2))
    sc=min(480/w_,170/h_);ox=30+col*560+(500-w_*sc)/2;oy=60+row*230+(170-h_*sc)/2
    cells+=f'<text x="{30+col*560}" y="{34+row*230}" font-family="Arial" font-size="15" fill="#888">{k}</text><g transform="translate({ox} {oy}) scale({sc})">{inner}</g>'
sheet=f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="720" viewBox="0 0 {W} 720"><rect width="{W}" height="720" fill="#fff"/>{cells}</svg>'
cairosvg.svg2png(bytestring=sheet.encode(),write_to=ROOT+"/logo-options/sheet2.png")
