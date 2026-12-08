"""Monólogo (5 hábitos de dinero): misma estética de Raúl, sin personajes duplicados. A = limpio, B = con imágenes."""
import cv2,numpy as np,subprocess,sys,os,glob,json
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from edl4 import *
import captions4
W,H=1080,1920
FB="../assets/fonts/Poppins-Bold.ttf"; FX="../assets/fonts/Poppins-ExtraBold.ttf"; FA="../assets/fonts/Anton-Regular.ttf"
YEL=(0xFF,0xD7,0x21)
CARD_Y2=1440; TITLE_CY=330; LABEL_SIZE=106; LABEL_Y=290; SUB_SIZE=56; SUB_TOP=1195; CARD_Y=320
IMG_W,IMG_H,IMG_CY=360,240,1035
IMG_CX=590          # un poco a la derecha para no tocar la columna del ranking
CIR_D=56; CIR_CX=58; CIR_Y0=590; CIR_DY=128; NAME_X=98; NAME_W=299   # ranking a la IZQUIERDA; borde derecho de la columna <= 397 px
Z_S,Z_X0,Z_Y0=1.25,0,88   # ventana pegada al borde izquierdo del clip (x0=0): Raúl se reencuadra a la derecha sin salir del clip
TITLE_YEL=(0xFF,0xD7,0x21); TITLE_RED=(0xFF,0x38,0x38)
import os
SUB_SHADOW=float(os.environ.get('SUB_SHADOW','0.7')); SUB_HALO=int(os.environ.get('SUB_HALO','2')); SUB_BLUR=float(os.environ.get('SUB_BLUR','3'))
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def eob(t): c1=1.70158; c3=c1+1; return 1+c3*(t-1)**3+c1*(t-1)**2
def text_block(lines,size=SUB_SIZE,fill=YEL,shadow_a=0.6,off=(0,4),blur=3,pad=22,lh=1.10,font=FB,halo=0):
    f=ImageFont.truetype(font,size); asc,desc=f.getmetrics()
    ws=[f.getlength(l) for l in lines]; w=int(max(ws))+2*pad; step=int(size*lh); h=step*(len(lines)-1)+asc+desc+2*pad
    sh=Image.new("RGBA",(w,h),(0,0,0,0)); fg=Image.new("RGBA",(w,h),(0,0,0,0))
    ds=ImageDraw.Draw(sh); df=ImageDraw.Draw(fg)
    for i,l in enumerate(lines):
        x=(w-f.getlength(l))/2; y=pad+i*step
        ds.text((x+off[0],y+off[1]),l,font=f,fill=(0,0,0,int(255*shadow_a)),stroke_width=halo,stroke_fill=(0,0,0,int(255*shadow_a)))
        df.text((x,y),l,font=f,fill=fill+(255,))
    sh=sh.filter(ImageFilter.GaussianBlur(blur))
    return np.array(Image.alpha_composite(sh,fg))
def text_left(lines,size,fill,font=FB,shadow_a=0.65,off=(0,3),blur=3,pad=16,lh=1.12):
    f=ImageFont.truetype(font,size); asc,desc=f.getmetrics(); step=int(size*lh)
    w=int(max(f.getlength(l) for l in lines))+2*pad; h=step*(len(lines)-1)+asc+desc+2*pad
    sh=Image.new("RGBA",(w,h),(0,0,0,0)); fg=Image.new("RGBA",(w,h),(0,0,0,0)); ds=ImageDraw.Draw(sh); df=ImageDraw.Draw(fg)
    for i,l in enumerate(lines):
        ds.text((pad+off[0],pad+i*step+off[1]),l,font=f,fill=(0,0,0,int(255*shadow_a)),stroke_width=1,stroke_fill=(0,0,0,int(255*shadow_a)))
        df.text((pad,pad+i*step),l,font=f,fill=fill+(255,))
    return np.array(Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)),fg))
def wrap_width(text,size,maxw,font=FB):
    f=ImageFont.truetype(font,size); lines=[];cur=""
    for w in text.split():
        t=(cur+" "+w).strip()
        if f.getlength(t)<=maxw or not cur: cur=t
        else: lines.append(cur); cur=w
    lines.append(cur); return lines
def headline(lines,sizes,colors,stroke=6,pad=26,lh=1.0,align='center',shadow_a=0.75,font=FA):
    fs=[ImageFont.truetype(font,z) for z in sizes]; ws=[f.getlength(l) for f,l in zip(fs,lines)]
    hs=[int(z*lh) for z in sizes]; w=int(max(ws))+2*pad+2*stroke; h=sum(hs)+2*pad+2*stroke+8
    sh=Image.new("RGBA",(w,h),(0,0,0,0)); fg=Image.new("RGBA",(w,h),(0,0,0,0)); ds=ImageDraw.Draw(sh); df=ImageDraw.Draw(fg); y=pad
    for f,l,c,hh,lw in zip(fs,lines,colors,hs,ws):
        x=(w-lw)/2 if align=='center' else pad+stroke
        ds.text((x,y+6),l,font=f,fill=(0,0,0,int(255*shadow_a)),stroke_width=stroke+1,stroke_fill=(0,0,0,int(255*shadow_a)))
        df.text((x,y),l,font=f,fill=c+(255,),stroke_width=stroke,stroke_fill=(10,6,6,255)); y+=hh
    return np.array(Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)),fg))
def soft_text(lines,size,fill=(255,255,255),font=FB,align='center',pad=24,lh=1.12,shadow_a=0.55,blur=7,off=(0,4)):
    f=ImageFont.truetype(font,size); asc,desc=f.getmetrics(); step=int(size*lh); ws=[f.getlength(l) for l in lines]
    w=int(max(ws))+2*pad; h=step*(len(lines)-1)+asc+desc+2*pad
    sh=Image.new("RGBA",(w,h),(0,0,0,0)); fg=Image.new("RGBA",(w,h),(0,0,0,0)); ds=ImageDraw.Draw(sh); df=ImageDraw.Draw(fg)
    for i,(l,lw) in enumerate(zip(lines,ws)):
        x=(w-lw)/2 if align=='center' else pad
        ds.text((x+off[0],pad+i*step+off[1]),l,font=f,fill=(0,0,0,int(255*shadow_a))); df.text((x,pad+i*step),l,font=f,fill=fill+(255,))
    return np.array(Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)),fg))
def wrap2(text,size,maxw,font=FB):
    f=ImageFont.truetype(font,size); ws=text.split(); best=None
    for k in range(1,len(ws)):
        a=" ".join(ws[:k]); b=" ".join(ws[k:]); w=max(f.getlength(a),f.getlength(b))
        if best is None or w<best[0]: best=(w,[a,b])
    one=f.getlength(text)
    return [text] if one<=maxw else (best[1] if best and best[0]<=maxw+1 else None)
def circle_num(n,d=CIR_D,ss_=4):
    S=d*ss_; im=Image.new("RGBA",(S+8*ss_,S+8*ss_),(0,0,0,0)); dr=ImageDraw.Draw(im); o=4*ss_
    dr.ellipse((o,o,o+S,o+S),fill=(0,0,0,235),outline=(255,255,255,255),width=int(3.2*ss_))
    f=ImageFont.truetype(FX,int(d*0.56)*ss_); t=str(n); l,tp,r,b=f.getbbox(t)
    dr.text((o+(S-(r-l))/2-l,o+(S-(b-tp))/2-tp-int(0.02*S)),t,font=f,fill=(255,255,255,255))
    return np.array(im.resize((d+8,d+8),Image.LANCZOS))
def blend(frame,rgba,cx,cy,opacity=1.0):
    h,w=rgba.shape[:2]; x0=int(round(cx-w/2)); y0=int(round(cy-h/2))
    X0,Y0=max(0,x0),max(0,y0); X1,Y1=min(W,x0+w),min(H,y0+h)
    if X1<=X0 or Y1<=Y0: return
    s=rgba[Y0-y0:Y1-y0,X0-x0:X1-x0]; a=(s[:,:,3:4].astype(np.float32)/255)*opacity
    rgb=s[:,:,2::-1].astype(np.float32)
    frame[Y0:Y1,X0:X1]=frame[Y0:Y1,X0:X1]*(1-a)+rgb*a
def scale_rgba(a,s): return cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC)
def rounded_image(path,w=IMG_W,h=IMG_H,r=22):
    im=Image.open(path).convert("RGB"); iw,ih=im.size; ar=w/h
    if iw/ih>ar: nw=int(ih*ar); im=im.crop(((iw-nw)//2,0,(iw-nw)//2+nw,ih))
    else: nh=int(iw/ar); t=(ih-nh)//3; im=im.crop((0,t,iw,t+nh))
    im=im.resize((w,h),Image.LANCZOS)
    pad=26; canvas=Image.new("RGBA",(w+2*pad,h+2*pad),(0,0,0,0))
    mask=Image.new("L",(w,h),0); ImageDraw.Draw(mask).rounded_rectangle((0,0,w-1,h-1),r,fill=255)
    shadow=Image.new("RGBA",canvas.size,(0,0,0,0)); sm=Image.new("L",canvas.size,0); sm.paste(mask,(pad,pad+6))
    shadow.putalpha(sm.point(lambda v:int(v*0.45))); shadow=shadow.filter(ImageFilter.GaussianBlur(9))
    canvas=Image.alpha_composite(canvas,shadow); tile=im.convert("RGBA"); tile.putalpha(mask); canvas.alpha_composite(tile,(pad,pad))
    return np.array(canvas)
def card_img(i,cache={}):
    if i in cache: return cache[i]
    im=cv2.imread(f"../work/card_clean/c_{i+1:03d}.png",cv2.IMREAD_UNCHANGED)
    crop=cv2.resize(im[70:200,95:450],None,fx=2.35,fy=2.35,interpolation=cv2.INTER_CUBIC)
    cache[i]=np.dstack([crop[:,:,2],crop[:,:,1],crop[:,:,0],crop[:,:,3]]); return cache[i]
class Reader:
    def __init__(s,take):
        s.p=subprocess.Popen(["ffmpeg","-v","error","-i",f"../material_original_4/clip_{take}.mp4","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE,bufsize=W*H*3*2)
        s.i=-1; s.f=None
    def get(s,idx):
        while s.i<idx:
            b=s.p.stdout.read(W*H*3)
            if len(b)<W*H*3: break
            s.f=np.frombuffer(b,np.uint8).reshape(H,W,3); s.i+=1
        return s.f
def word_t0(take,word,approx):
    ws=[w for w in captions4.fix(take,captions4.raw_words(take)) if w[0].rstrip('.,')==word and abs(w[1]-approx)<1.0]
    return to_edit(take,ws[0][1])/SPEED
def schedule(plan):
    out=[]
    for p in plan:
        t0=word_t0(p['take'],p['word'],p['approx'])+p.get('dt0',-0.1)
        out.append(dict(p,t0=t0,t1=t0+p.get('dur',2.4)))
    return out
def label_events(N):
    ev=[];prev=None
    for k in range(N):
        te=min(k*SPEED/FPS,edit_time_map()[1]-1e-3); take,t=src_info(te); l=label_at(take,t)
        if l!=prev:
            if l: ev.append((k/FPS,l))
            prev=l
    return ev
def main(outA,outB,plan,test_frames=None):
    mp,tot=edit_time_map(); OUT_DUR=tot/SPEED; N=int(round(OUT_DUR*FPS))
    caps=captions4.build(); cap_cache={}
    sched=[]
    imgs={}
    
    RT=captions4.rank_times()
    T_RANK=RT[0]['t_num']-0.85          # arranca el ranking justo cuando dice "Hábito número 1"
    json.dump([r['t_num'] for r in RT],open("../work10/rank_events.json","w")); json.dump([r['t_name'] for r in RT],open("../work10/name_events.json","w"))
    TITLE_TXT="CINCO HÁBITOS DE DINERO QUE PUEDEN CAMBIAR TU VIDA"
    title_bottom=soft_text(["CINCO HÁBITOS","DE DINERO QUE PUEDEN","CAMBIAR TU VIDA"],68,font=FX,lh=1.08,shadow_a=0.6,blur=8)
    title_top=soft_text(["CINCO HÁBITOS DE DINERO","QUE PUEDEN CAMBIAR TU VIDA"],46,font=FX,lh=1.1,shadow_a=0.6,blur=7)
    circs={r['n']:circle_num(r['n']) for r in RT}
    NS=33
    names={}
    for r in RT:
        nsz=NS; ln=None
        while ln is None and nsz>=22:
            ln=wrap2(r['text'],nsz,NAME_W,font=FB)
            if ln is None: nsz-=1
        assert ln, r['text']; print('nombre',r['n'],nsz,ln,flush=True)
        names[r['n']]=soft_text(ln,nsz,font=FB,align='left',pad=14,lh=1.08,shadow_a=0.6,blur=5)
    caps=[c for c in caps if c[2]>T_RANK+0.05]       # el titular ocupa la zona de subtítulos hasta que arranca el ranking
    rd={t:Reader(t) for t in ('75732','75542')} if test_frames is None else {}
    yy=np.arange(H,dtype=np.float32)[:,None,None]
    shade=1-0.40*ss(120,260,yy)*(1-ss(380,520,yy))
    def enc(path): return subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","slow","-crf","17","-pix_fmt","yuv420p","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709",path],stdin=subprocess.PIPE)
    eA=enc(outA) if outA else None; eB=enc(outB) if outB else None
    rng=np.random.default_rng(3); cur_label=None; label_t0=0
    for k in (range(N) if test_frames is None else test_frames):
        te=min(k*SPEED/FPS,tot-1e-3); take,tsrc=src_info(te); out_t=k/FPS
        fi=int(round(tsrc*30))
        if test_frames is None: img=rd[take].get(fi)
        else:
            cap=cv2.VideoCapture(f"../material_original_4/clip_{take}.mp4"); cap.set(cv2.CAP_PROP_POS_FRAMES,fi); img=cap.read()[1]
        zp=ss(T_RANK-0.15,T_RANK+0.55,out_t); zs=1+(Z_S-1)*zp; zx=Z_X0*zp; zy=Z_Y0*zp
        M=np.float32([[zs,0,-zx*zs],[0,zs,-zy*zs]])
        base=cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE) if zp>0 else img
        fr=base.astype(np.float32)*shade
        # transición breve de luz al aparecer cada nombre nuevo (barrido suave + leve realce)
        for r in RT:
            p=(out_t-r['t_name'])/0.5
            if 0<=p<1:
                bump=np.sin(np.pi*p)**2; cxl=-200+1500*p
                band=np.exp(-((np.arange(W,dtype=np.float32)-cxl)/180.0)**2)[None,:,None]
                fr=fr*(1+0.06*bump)+band*26*bump+10*bump
        fr+=rng.normal(0,1.6,fr.shape[:2])[:,:,None].astype(np.float32); fr=np.clip(fr,0,255)
        t_card=OUT_DUR-1.85
        # titular abajo (zona de subtítulos) hasta que arranca el ranking; luego arriba en dos líneas
        if out_t<T_RANK:
            u=min(1,out_t/0.25); op=min(1,u*1.8)*(1-ss(T_RANK-0.18,T_RANK,out_t))
            blend(fr,scale_rgba(title_bottom,0.9+0.1*eob(u)) if u<1 else title_bottom,540,1255,op)
        elif out_t<t_card-0.1:
            u=min(1,(out_t-T_RANK)/0.25); op=min(1,u*1.8)*(1-ss(t_card-0.45,t_card-0.1,out_t))
            blend(fr,scale_rgba(title_top,0.9+0.1*eob(u)) if u<1 else title_top,540,TITLE_CY,op)
        # ranking: círculos 1-5 al arrancar; el nombre se revela cuando Raúl lo dice y se queda
        for r in RT:
            cy=CIR_Y0+(r['n']-1)*CIR_DY; ts=T_RANK+0.05*(r['n']-1)
            if out_t>=ts:
                u=min(1,(out_t-ts)/0.22); lay=circs[r['n']]
                sc=0.6+0.4*eob(u)
                if out_t>=r['t_num']:                                    # pulso cuando dice ese número
                    p=(out_t-r['t_num'])/0.35
                    if p<1: sc*=1+0.14*np.sin(np.pi*p)
                blend(fr,scale_rgba(lay,sc) if abs(sc-1)>1e-3 else lay,CIR_CX,cy,min(1,u*1.8))
            if out_t>=r['t_name']:
                u=min(1,(out_t-r['t_name'])/0.25); lay=names[r['n']]
                blend(fr,lay,NAME_X-14+lay.shape[1]/2-18*(1-u),cy,min(1,u*1.6))
        # subtítulos
        for lines,t0,t1,_,_ in caps:
            if t0<=out_t<t1:
                key=tuple(lines)
                if key not in cap_cache: cap_cache[key]=text_block(list(lines),shadow_a=SUB_SHADOW,halo=SUB_HALO,blur=SUB_BLUR)
                lay=cap_cache[key]; blend(fr,lay,540,SUB_TOP+lay.shape[0]//2-22)
        # tarjeta de Follow (arriba, últimos 1.85 s)
        ct=out_t-(OUT_DUR-1.85)
        if ct>=0:
            c=ct if ct<0.6 else ct+0.4; blend(fr,card_img(min(int(c*60),155)),540,CARD_Y2)
        bufA=np.clip(fr,0,255).astype(np.uint8)
        if eA: eA.stdin.write(bufA.tobytes())
        if eB or test_frames is not None:
            frB=fr.copy()
            for s in sched:
                tt=out_t-s['t0']
                if 0<=tt<=s['t1']-s['t0']:
                    dur=s['t1']-s['t0']; lay=imgs[s['file']]
                    if tt<0.2: u=tt/0.2; sc=0.80+0.20*eob(u); op=min(1,u*1.6); yoff=int(26*(1-u))
                    elif tt>dur-0.16: u=(tt-(dur-0.16))/0.16; sc=1-0.08*u; op=1-u; yoff=int(-8*u)
                    else: sc,op,yoff=1.0,1.0,0
                    blend(frB,scale_rgba(lay,sc) if abs(sc-1)>1e-3 else lay,IMG_CX,IMG_CY+yoff,op)
            bufB=np.clip(frB,0,255).astype(np.uint8)
            if eB: eB.stdin.write(bufB.tobytes())
            if test_frames is not None: cv2.imwrite(f"../work10/t_{k:04d}.jpg",bufB)
        if k%120==0: print("frame",k,"/",N,flush=True)
    for e in (eA,eB):
        if e: e.stdin.close(); e.wait()
if __name__=="__main__":
    plan=[]
    if sys.argv[1]=="test": main(None,None,plan,test_frames=[int(x) for x in sys.argv[2:]])
    else: main(sys.argv[1] if sys.argv[1]!="-" else None,sys.argv[2] if len(sys.argv)>2 and sys.argv[2]!="-" else None,plan)
