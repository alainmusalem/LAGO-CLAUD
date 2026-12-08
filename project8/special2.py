import cv2,numpy as np,subprocess,json,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from edl8 import *
W,H=1080,1920
FB="../assets/fonts/Poppins-Bold.ttf"; FX="../assets/fonts/Poppins-ExtraBold.ttf"; YEL=(0xFF,0xD7,0x21)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def eob(t): c1=1.70158; c3=c1+1; return 1+c3*(t-1)**3+c1*(t-1)**2
def soft(lines,size,fill=(255,255,255),font=FX,pad=24,lh=1.1,sh=0.6,blur=7,off=(0,4),halo=0):
    f=ImageFont.truetype(font,size); asc,desc=f.getmetrics(); step=int(size*lh); ws=[f.getlength(l) for l in lines]
    w=int(max(ws))+2*pad; h=step*(len(lines)-1)+asc+desc+2*pad
    s=Image.new("RGBA",(w,h),(0,0,0,0)); g=Image.new("RGBA",(w,h),(0,0,0,0)); ds=ImageDraw.Draw(s); dg=ImageDraw.Draw(g)
    for i,(l,lw) in enumerate(zip(lines,ws)):
        x=(w-lw)/2; ds.text((x+off[0],pad+i*step+off[1]),l,font=f,fill=(0,0,0,int(255*sh)),stroke_width=halo,stroke_fill=(0,0,0,int(255*sh))); dg.text((x,pad+i*step),l,font=f,fill=fill+(255,))
    return np.array(Image.alpha_composite(s.filter(ImageFilter.GaussianBlur(blur)),g))
def card(path,w,h=None,r=26,crop=None):
    im=Image.open(path).convert("RGB")
    if crop: im=im.crop(crop)
    if h is None: h=int(w*im.height/im.width)
    im=im.resize((w,h),Image.LANCZOS); pad=26; c=Image.new("RGBA",(w+2*pad,h+2*pad),(0,0,0,0))
    m=Image.new("L",(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),r,fill=255)
    sh=Image.new("RGBA",c.size,(0,0,0,0)); sm=Image.new("L",c.size,0); sm.paste(m,(pad,pad+6)); sh.putalpha(sm.point(lambda v:int(v*0.45))); sh=sh.filter(ImageFilter.GaussianBlur(9))
    c=Image.alpha_composite(c,sh); t=im.convert("RGBA"); t.putalpha(m); c.alpha_composite(t,(pad,pad)); return np.array(c)
def blend(fr,rgba,cx,cy,op=1.0):
    h,w=rgba.shape[:2]; x0=int(round(cx-w/2)); y0=int(round(cy-h/2)); X0,Y0=max(0,x0),max(0,y0); X1,Y1=min(W,x0+w),min(H,y0+h)
    if X1<=X0 or Y1<=Y0: return
    s=rgba[Y0-y0:Y1-y0,X0-x0:X1-x0]; a=(s[:,:,3:4].astype(np.float32)/255)*op
    fr[Y0:Y1,X0:X1]=fr[Y0:Y1,X0:X1]*(1-a)+s[:,:,2::-1].astype(np.float32)*a
def scl(a,s): return cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC)
def card_img(i,cache={}):
    if i in cache: return cache[i]
    im=cv2.imread(f"../work/card_clean/c_{i+1:03d}.png",cv2.IMREAD_UNCHANGED)
    c=cv2.resize(im[70:200,95:450],None,fx=2.35,fy=2.35,interpolation=cv2.INTER_CUBIC)
    cache[i]=np.dstack([c[:,:,2],c[:,:,1],c[:,:,0],c[:,:,3]]); return cache[i]
# ---------------- subtítulos ----------------
FBF=ImageFont.truetype(FB,56); MAXW=860
WEAK={'LA','EL','DE','QUE','EN','Y','A','UN','UNA','LAS','LOS','TU','TE','SE','NO','CON','O','PARA','LO','SUS','MIS','MI','DEL','AL','POR','ES','HOY'}
def wrap(ws):
    t=" ".join(ws)
    if FBF.getlength(t)<=MAXW: return [t]
    best=None
    for k in range(1,len(ws)):
        a=" ".join(ws[:k]); b=" ".join(ws[k:]); w=max(FBF.getlength(a),FBF.getlength(b))
        if w<=MAXW and (best is None or w<best[0]): best=(w,[a,b])
    return best[1] if best else None
def chunk(ws,maxn=8):
    n=len(ws); INF=1e9; best=[INF]*(n+1); prv=[0]*(n+1); best[0]=0
    for j in range(1,n+1):
        for i in range(max(0,j-maxn),j):
            seg=ws[i:j]; ln=wrap([x[0] for x in seg])
            if ln is None: continue
            k=j-i; dur=seg[-1][2]-seg[0][1]; c=1.5+max(0,5-k)*0.5+(2.0 if dur<0.7 else 0)
            if len(ln)==2 and min(len(ln[0]),len(ln[1]))<8: c+=0.8
            l=seg[-1][0]
            if l.endswith(('.',',')): c-=0.5
            elif l.strip('.,') in WEAK: c+=0.9
            if best[i]+c<best[j]: best[j]=best[i]+c; prv[j]=i
    out=[];j=n
    while j>0: i=prv[j]; out.append(ws[i:j]); j=i
    return out[::-1]
def words():
    ws=[]
    for s in json.load(open("../work8/trm.json")):
        for w,a,b in s["w"]:
            t=w.strip().upper().replace("¿","").replace("?","")
            if t: ws.append((t,a,b))
    return ws
SUB_Y=1165
T30,TFB,TFB_END,TIG,TIG_END=12.0,13.4,14.75,14.8,16.0
HIDE=(11.95,14.75)
GRAT=[("QUIENES VEN MIS VIDEOS",45.2),("QUIENES LO COMPARTEN",46.94),("QUIENES ME HACEN PREGUNTAS",48.54),("QUIENES ME CUESTIONAN",51.14)]
def build_caps():
    ws=words(); caps=[]; chips0=to_edit(45.2)-0.03
    for n,a,b in U:
        lw=[w for w in ws if a-0.2<=w[1]<b-0.05]
        # sin duplicar: el "30 MIL"/tarjetas y la lista de gratitud ocupan la zona de subtítulos
        lw=[w for w in lw if not (HIDE[0]<=to_edit(w[1])<HIDE[1])]
        if n=="J": lw=[w for w in lw if w[1]<45.15]            # solo «GRACIAS A»; las etiquetas llevan el resto
        if not lw: continue
        groups=[[w for w in lw if to_edit(w[1])<HIDE[0]],[w for w in lw if to_edit(w[1])>=HIDE[1]]]
        for g in groups:
            if not g: continue
            for c in chunk(g):
                st=c[0][1]; en=c[-1][2]+0.12
                toks=[x[0] for x in c]; toks[-1]=toks[-1].rstrip('.')
                caps.append((wrap(toks),to_edit(st),min(to_edit(en),HIDE[0]) if to_edit(st)<HIDE[0] else to_edit(en)))
    # alargar cada subtítulo hasta el siguiente si el hueco es < 0.35 s
    caps.sort(key=lambda c:c[1])
    for i in range(len(caps)-1):
        gap=caps[i+1][1]-caps[i][2]
        if caps[i][2]<=HIDE[0]+0.05 and caps[i+1][1]>=HIDE[1]-0.1: continue
        if 0<gap<0.35 or gap<0: caps[i]=(caps[i][0],caps[i][1],caps[i+1][1]-0.02 if gap<0 else caps[i+1][1])
    caps=[(l,a,(min(b,chips0-0.02) if l==['GRACIAS A'] else b)) for l,a,b in caps]
    return caps
# (inicio, fin de la frase, zoom máx.) en tiempo de edición; después abre el encuadre en 0.9 s
MOVES=[(8.40,10.78,1.05),(18.70,21.70,1.045),(29.18,35.68,1.06),(49.63,54.23,1.06)]
OPEN=0.9; ZC=(540,600)
def zoom_at(t):
    for a,b,zm in MOVES:
        if a<=t<b: return 1+(zm-1)*ss(a,b,t)
        if b<=t<b+OPEN: return 1+(zm-1)*(1-ss(b,b+OPEN,t))
    return 1.0
def main(out,test=None):
    N=int(round(TOTAL*FPS)); caps=build_caps(); cc={}
    T_END=TOTAL; T_CARD=T_END-1.85
    json.dump({"T30":T30,"TFB":TFB,"TIG":TIG,"chips":[to_edit(t)-0.03 for _,t in GRAT],"card":T_CARD,"total":TOTAL},open("../work8/special_events.json","w"))
    title=soft(["UN VIDEO DIFERENTE"],66,pad=24); big=soft(["30 MIL"],250,pad=30,blur=10,sh=0.65)
    fbc=card("../material_special30k/IMG_9172.png",520); igc=card("../material_special30k/IMG_9182.png",900,crop=(360,280,1170,400),r=22)
    chips=[soft([t],44,pad=18,blur=5,sh=0.65) for t,_ in GRAT]; chip_t=[to_edit(t)-0.03 for _,t in GRAT]; chip_end=to_edit(52.25)+0.15
    enc=None
    if out: enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","slow","-crf","17","-pix_fmt","yuv420p","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709",out],stdin=subprocess.PIPE)
    # lectura secuencial del original
    p=subprocess.Popen(["ffmpeg","-v","error","-i","../material_special30k/selfie.mp4","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE,bufsize=W*H*3*2)
    ks=range(N) if test is None else test
    need={int(round(src_at(min(k/FPS,TOTAL-1e-3))*30)):k for k in ks}; maxf=max(need); i=0; got={}
    while i<=maxf:
        b=p.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        if i in need: got[i]=np.frombuffer(b,np.uint8).reshape(H,W,3).copy()
        i+=1
    p.kill()
    for k in ks:
        t=min(k/FPS,TOTAL-1e-3); fi=int(round(src_at(t)*30)); z=zoom_at(t)
        img=got[fi]
        if z>1.0005: img=cv2.warpAffine(img,np.float32([[z,0,ZC[0]*(1-z)],[0,z,ZC[1]*(1-z)]]),(W,H),flags=cv2.INTER_LANCZOS4)
        fr=img.astype(np.float32)
        # luz suave en el reveal
        pr=(t-T30)/0.55
        if 0<=pr<1:
            bump=np.sin(np.pi*pr)**2; cx=-200+1500*pr; band=np.exp(-((np.arange(W,dtype=np.float32)-cx)/180.0)**2)[None,:,None]
            fr=fr*(1+0.06*bump)+band*26*bump+10*bump
        # título del gancho
        if 0.1<=t<2.4:
            u=min(1,(t-0.1)/0.22); op=min(1,u*1.8)*(1-ss(2.15,2.4,t)); blend(fr,scl(title,0.9+0.1*eob(u)) if u<1 else title,540,SUB_Y+115,op)
        # subtítulos
        for lines,a,bb in caps:
            if a<=t<bb:
                key=tuple(lines)
                if key not in cc: cc[key]=soft(list(lines),56,YEL,font=FB,pad=22,sh=0.7,blur=3,halo=2)
                blend(fr,cc[key],540,SUB_Y)
        # 30 MIL
        if T30<=t<TFB:
            u=min(1,(t-T30)/0.2); op=min(1,u*1.8)*(1-ss(TFB-0.2,TFB-0.05,t)); blend(fr,scl(big,0.8+0.2*eob(u)) if u<1 else big,540,1250,op)
        if TFB<=t<TFB_END:
            u=min(1,(t-TFB)/0.2); op=min(1,u*1.8)*(1-ss(TFB_END-0.18,TFB_END,t)); blend(fr,scl(fbc,0.8+0.2*eob(u)) if u<1 else fbc,540,1235,op)
        if TIG<=t<TIG_END:
            u=min(1,(t-TIG)/0.2); op=min(1,u*1.8)*(1-ss(TIG_END-0.18,TIG_END,t)); blend(fr,scl(igc,0.85+0.15*eob(u)) if u<1 else igc,540,1395,op)
        # lista de gratitud
        for j,(lay,ts) in enumerate(zip(chips,chip_t)):
            if ts<=t<chip_end:
                u=min(1,(t-ts)/0.22); op=min(1,u*1.7)*(1-ss(chip_end-0.2,chip_end,t)); blend(fr,lay,540+14*(1-u),1130+75*j,op)
        # cierre: tarjeta de Follow
        ct=t-T_CARD
        if ct>=0:
            c=ct if ct<0.6 else ct+0.4; blend(fr,card_img(min(int(c*60),155)),540,1440)
        buf=np.clip(fr,0,255).astype(np.uint8)
        if enc: enc.stdin.write(buf.tobytes())
        else: cv2.imwrite(f"../work8/sb/v2_{k:04d}.jpg",buf)
        if k%150==0: print("frame",k,"/",N,flush=True)
    if enc: enc.stdin.close(); enc.wait()
if __name__=="__main__":
    if sys.argv[1]=="test": main(None,[int(x) for x in sys.argv[2:]])
    else: main(sys.argv[1])
