import re,json,sys
import os
SRC=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","texts","gorin-src")
BOOKS=[("chi","地の巻","The Book of Earth"),("mizu","水の巻","The Book of Water"),("hi","火の巻","The Book of Fire"),("kaze","風の巻","The Book of Wind"),("ku","空の巻","The Book of the Void")]
MAX=650
def units(path):
    txt=open(path).read()
    # tokens: page markers and text
    parts=re.split(r'\[(\d+)\]\s*',txt)
    seq=[]  # list of (page, char)
    page=None
    for i,p in enumerate(parts):
        if i%2==1: page=int(p); seq.append((page,'\x00')); continue
        for ch in p.replace('\n',''):
            seq.append((page,ch))
    # split at ¶
    out=[];cur=[]
    for pg,ch in seq:
        if ch=='¶':
            if any(c not in '\x00' for _,c in cur): out.append(cur)
            cur=[]; continue
        cur.append((pg,ch))
    if any(c!='\x00' for _,c in cur): out.append(cur)
    res=[]
    for u in out:
        # split long units at page markers, cutting at last '、' before marker
        chunks=[];start=0
        text=[c for _,c in u]; pages=[p for p,_ in u]
        n=len(u)
        while True:
            seg=''.join(text[start:]).replace('\x00','')
            if len(seg)<=MAX: chunks.append((start,n));break
            # find page marker positions after start+250
            best=None
            for k in range(start+250,n):
                if text[k]=='\x00':
                    j=k-1
                    while j>start and text[j]!='、': j-=1
                    if j>start+150: best=j+1
                    if best and len(''.join(text[start:best]).replace('\x00',''))>=250: break
            if not best or best>=n-80: chunks.append((start,n));break
            chunks.append((start,best)); start=best
        for a,b in chunks:
            s=''.join(text[a:b]).replace('\x00','').strip()
            if not s: continue
            pg=[pages[k] for k in range(a,b) if text[k]!='\x00']
            res.append({"page":pg[0],"pageEnd":pg[-1],"ja":s})
    return res
if __name__=="__main__":
    allc=[]
    for bid,ja,en in BOOKS:
        for i,c in enumerate(units(f"{SRC}/{bid}.txt")):
            c["id"]=f"{bid}-{i+1:02d}"; allc.append(c)
    json.dump(allc,open(f"{SRC}/chunks.json","w"),ensure_ascii=False,indent=0)
    for c in allc: print(c["id"],c["page"],c["pageEnd"],len(c["ja"]),c["ja"][:30])
