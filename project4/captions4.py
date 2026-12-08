import json,re
from PIL import ImageFont
from edl4 import *
FB="../assets/fonts/Poppins-Bold.ttf"
SIZE=56; MAXW=860
F=ImageFont.truetype(FB,SIZE)
TR={t:f'../work4/trm_{t}.json' for t in ('75732','75542')}
def raw_words(take):
    ws=[]
    for s in json.load(open(TR[take])):
        for w,a,b in s['w']:
            t=re.sub(r"[;:¡!¿?]","",w.strip()).upper()
            if t: ws.append((t,a,b))
    return ws
def fix(take,ws):
    """correcciones comprobadas contra el audio"""
    out=[];i=0
    while i<len(ws):
        t,a,b=ws[i]
        if take=='75542' and t=='SE' and i+1<len(ws) and ws[i+1][0]=='PARA':          # "se para" -> "separa"
            out.append(('SEPARA',a,ws[i+1][2])); i+=2; continue
        if take=='75732' and t=='ESPERE' and i+1<len(ws) and ws[i+1][0]=='SABER' and ws[i-1][0]=='NO':
            _,a2,b2=ws[i+1]; mid=(a2+b2)/2                                              # "no espere saber" -> "no esperes a ver"
            out+= [('ESPERES',a,a2),('A',a2,mid),('VER',mid,b2)]; i+=2; continue
        out.append((t,a,b)); i+=1
    return out
WEAK={'LA','EL','DE','QUE','EN','Y','A','UN','UNA','LAS','LOS','TU','TE','SE','NO','CON','O','PARA','LO','SUS','MIS','MI','DEL','AL','POR','UNOS','ES'}
def wrap(words,maxw=MAXW):
    txt=" ".join(words)
    if F.getlength(txt)<=maxw: return [txt]
    best=None
    for k in range(1,len(words)):
        a=" ".join(words[:k]); b=" ".join(words[k:]); w=max(F.getlength(a),F.getlength(b))
        if w<=maxw and (best is None or w<best[0]): best=(w,[a,b])
    return best[1] if best else None
def chunk(ws,maxn=9):
    n=len(ws); INF=1e9; best=[INF]*(n+1); prv=[0]*(n+1); best[0]=0
    for j in range(1,n+1):
        for i in range(max(0,j-maxn),j):
            seg=ws[i:j]; ln=wrap([x[0] for x in seg])
            if ln is None: continue
            k=j-i; dur=seg[-1][2]-seg[0][1]
            c=1.5+max(0,5-k)*0.5+(2.0 if dur<0.7 else 0)
            if len(ln)==2 and min(len(ln[0]),len(ln[1]))<8: c+=0.8
            last=seg[-1][0]
            if last.endswith('.') or last.endswith(','): c-=0.5
            elif last.strip('.,') in WEAK: c+=0.9
            if best[i]+c<best[j]: best[j]=best[i]+c; prv[j]=i
    out=[];j=n
    while j>0: i=prv[j]; out.append(ws[i:j]); j=i
    return out[::-1]
def build():
    caps=[]
    for take,on,off,wst in UNITS:
        ws=fix(take,raw_words(take))
        lw=[w for w in ws if on-0.35<=w[1]<off+0.05]
        lw=[(t,max(a,on-0.02) if i==0 else a, min(b,off+0.05)) for i,(t,a,b) in enumerate(lw)]
        lw=[(t,a,max(b,a+0.12)) for t,a,b in lw]
        ch=chunk(lw)
        for i,c in enumerate(ch):
            st=c[0][1]; en=c[-1][2]
            if i+1<len(ch):
                nxt=ch[i+1][0][1]; en=nxt if nxt-en<0.35 else en+0.12
            else: en=en+0.15
            toks=[x[0] for x in c]; toks[-1]=toks[-1].rstrip('.')
            caps.append((wrap(toks),to_edit(take,st)/SPEED,to_edit(take,en)/SPEED,take,st))
    caps.sort(key=lambda c:c[1]); return caps
if __name__=="__main__":
    for c in build(): print(f"{c[1]:.2f}-{c[2]:.2f}"," / ".join(c[0]))
