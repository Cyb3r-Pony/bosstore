"""Chunked translation helper. snapshot: freeze todo list; show A B: print units A..B; save FILE: merge {id: translation} JSON from stdin-file into data/en/."""
import json, sys, os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/_tools/data/"
snap=R+"en_snapshot.json"
cmd=sys.argv[1]
if cmd=="snapshot":
    d=json.load(open(R+"en_todo.json")); json.dump(list(d.keys()),open(snap,"w"),ensure_ascii=False); print(len(d))
elif cmd=="show":
    L=json.load(open(snap)); a,b=int(sys.argv[2]),int(sys.argv[3])
    for i in range(a,min(b,len(L))): print(f"[{i}] {L[i]}")
elif cmd=="next":
    L=json.load(open(snap)); budget=int(sys.argv[2]); n=0; i=0
    while i<len(L) and n<budget:
        print(f"[{i}] {L[i]}"); n+=len(L[i]); i+=1
    print("-- shown",i,"of",len(L))
elif cmd=="save":
    L=json.load(open(snap)); name=sys.argv[2]; tr=json.load(open(sys.argv[3]))
    out={}
    for k,v in tr.items(): out[L[int(k)]]=v
    path=R+"en/"+name+".json"; cur=json.load(open(path)) if os.path.exists(path) else {}
    cur.update(out); json.dump(cur,open(path,"w"),ensure_ascii=False,indent=0); print("saved",len(out),"total",len(cur))
