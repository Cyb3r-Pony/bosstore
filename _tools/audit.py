import glob,re,os,collections,sys
from html.parser import HTMLParser
import os as _o
R=_o.path.dirname(_o.path.dirname(_o.path.abspath(__file__)))+'/'
VOID={'meta','link','img','br','hr','input','source','area','base','col','embed','param','track','wbr','path','circle','rect','line','polyline','polygon'}
class P(HTMLParser):
    def __init__(s):
        super().__init__();s.st=[];s.err=[];s.ids=collections.Counter();s.imgs=0;s.noalt=0;s.h1=0;s.p_block=0;s.a_in_a=0;s.sizes=0
    def handle_starttag(s,t,a):
        d=dict(a)
        if 'id' in d:s.ids[d['id']]+=1
        if t=='img':
            s.imgs+=1
            if 'alt' not in d:s.noalt+=1
            if 'width' not in d and 'height' not in d: s.sizes+=1
        if t=='h1':s.h1+=1
        if t in ('table','div','ul','ol','h3','h4') and 'p' in s.st: s.p_block+=1
        if t=='a' and 'a' in s.st: s.a_in_a+=1
        if t not in VOID and not t.startswith('svg'): s.st.append(t)
        elif t=='svg': s.st.append(t)
    def handle_startendtag(s,t,a):
        if t=='svg':pass
        d=dict(a)
        if 'id' in d:s.ids[d['id']]+=1
    def handle_endtag(s,t):
        if t in VOID: return
        if t in s.st:
            while s.st and s.st[-1]!=t:
                s.err.append('unclosed <%s>'%s.st.pop())
            s.st.pop()
        else: s.err.append('stray </%s>'%t)
res=collections.defaultdict(list)
files=[f for f in glob.glob(R+'*.html')+glob.glob(R+'produkti/*.html') if 'запазен' not in f]
for f in files:
    t=open(f,encoding='utf-8').read();p=P();p.feed(t)
    n=os.path.relpath(f,R)
    if p.err: res['tag-balance'].append((n,collections.Counter(p.err).most_common(3)))
    d=[k for k,v in p.ids.items() if v>1]
    if d: res['dup-ids'].append((n,d[:3]))
    if p.noalt: res['img-no-alt'].append((n,p.noalt))
    if p.h1!=1: res['h1-count'].append((n,p.h1))
    if p.p_block: res['block-inside-p'].append((n,p.p_block))
    if p.a_in_a: res['a-in-a'].append((n,p.a_in_a))
    if not re.search(r'<meta name="description"',t): res['no-meta-desc'].append(n)
    if 'rel="canonical"' not in t: res['no-canonical']+= [n] if n=='index.html' else []
    m=re.search(r'<title>(.*?)</title>',t,re.S)
    if m and len(m.group(1))>70: res['long-title'].append((n,len(m.group(1))))
    if p.sizes: res['img-no-dimensions'].append((n,p.sizes))
    if 'onclick=' in t: res['inline-handler'].append(n)
for k,v in res.items(): print(k,len(v),v[:4])
print('files',len(files))
