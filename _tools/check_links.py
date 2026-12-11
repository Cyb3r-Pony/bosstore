import re,os,glob,sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
files=[f for f in glob.glob('*.html')+glob.glob('produkti/*.html') if not f.startswith('запазен')]
skip=set(sys.argv[1:])
ids={f:set(re.findall(r'id="([^"]+)"',open(f,encoding='utf-8').read())) for f in files}
bad=[];n=0
for f in files:
    if f in skip: continue
    t=open(f,encoding='utf-8').read();base=os.path.dirname(f)
    for m in re.finditer(r'(?:href|src)="([^"]+)"',t):
        u=m.group(1)
        if u.startswith(('http','mailto:','tel:','data:')):continue
        u=u.split('?')[0] if '#' not in u.split('?')[0] else u; path,_,frag=u.partition('#');path=path.split('?')[0];n+=1
        if not path and frag:
            if frag not in ids[f]: bad.append((f,u,'anchor'))
            continue
        tgt=os.path.normpath(os.path.join(base,path))
        if not os.path.exists(tgt): bad.append((f,u,'file'));continue
        if frag and tgt.endswith('.html') and frag not in ids.get(tgt,set()): bad.append((f,u,'anchor'))
print('refs checked',n,'problems',len(bad));print(bad[:15])
