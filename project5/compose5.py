"""Monólogo (5 hábitos de dinero): misma estética de Raúl, sin personajes duplicados. A = limpio, B = con imágenes."""
import cv2,numpy as np,subprocess,sys,os,glob,json
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from edl4 import *
import captions4
W,H=1080,1920
FB="../assets/fonts/Poppins-Bold.ttf"; FX="../assets/fonts/Poppins-ExtraBold.ttf"
YEL=(0xFF,0xD7,0x21)
TITLE_CY=345; LABEL_SIZE=106; LABEL_Y=290; SUB_SIZE=56; SUB_TOP=1195; CARD_Y=320
IMG_W,IMG_H,IMG_CY=360,240,1035
IMG_CX=590          # un poco a la derecha para no tocar la columna del ranking
COL_X=40; COL_Y=452; COL_H=140; NAME_X=122; NAME_W=268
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
    crop=cv2.resize(im[70:200,95:450],None,fx=1.75,fy=1.75,interpolation=cv2.INTER_CUBIC)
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
    sched=schedule(plan) if plan else []
    imgs={p['file']:rounded_image(p['file']) for p in sched}
    json.dump(sched,open("../work5/image_schedule.json","w"),ensure_ascii=False,indent=1)
    
    RT=captions4.rank_times()
    json.dump([r['t_num'] for r in RT],open("../work5/rank_events.json","w"))
    title=text_block(["5 HÁBITOS DE DINERO","QUE PUEDEN CAMBIAR","TU VIDA EN UN AÑO"],size=54,fill=(255,255,255),shadow_a=0.6,off=(0,4),blur=4,pad=24,lh=1.04,font=FX)
    nums={r['n']:text_left([str(r['n'])],84,YEL,font=FX,pad=14) for r in RT}
    names={r['n']:text_left(wrap_width(r['text'],31,NAME_W),31,(255,255,255),font=FB,pad=14,lh=1.08) for r in RT}
    rd={t:Reader(t) for t in ('75732','75542')} if test_frames is None else {}
    yy=np.arange(H,dtype=np.float32)[:,None,None]
    shade=1-0.40*ss(120,260,yy)*(1-ss(380,520,yy))
    xx=np.arange(W,dtype=np.float32)[None,:,None]
    shade=shade*(1-0.30*(1-ss(250,430,xx))*ss(400,500,yy)*(1-ss(1130,1190,yy)))   # velo suave a la izquierda para leer el ranking
    def enc(path): return subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","slow","-crf","17","-pix_fmt","yuv420p","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709",path],stdin=subprocess.PIPE)
    eA=enc(outA) if outA else None; eB=enc(outB) if outB else None
    rng=np.random.default_rng(3); cur_label=None; label_t0=0
    for k in (range(N) if test_frames is None else test_frames):
        te=min(k*SPEED/FPS,tot-1e-3); take,tsrc=src_info(te); out_t=k/FPS
        fi=int(round(tsrc*30))
        if test_frames is None: img=rd[take].get(fi)
        else:
            cap=cv2.VideoCapture(f"../material_original_4/clip_{take}.mp4"); cap.set(cv2.CAP_PROP_POS_FRAMES,fi); img=cap.read()[1]
        fr=img.astype(np.float32)*shade
        fr+=rng.normal(0,1.6,fr.shape[:2])[:,:,None].astype(np.float32); fr=np.clip(fr,0,255)
        # título (frase exacta del gancho) — se retira antes de la tarjeta de Follow
        t_card=OUT_DUR-1.85
        if out_t<t_card-0.1:
            u=min(1,out_t/0.25); op=min(1,u*1.8)*(1-ss(t_card-0.45,t_card-0.1,out_t))
            blend(fr,scale_rgba(title,0.9+0.1*eob(u)) if u<1 else title,540,TITLE_CY,op)
        # ranking a la izquierda: número cuando lo dice, nombre cuando lo dice; se mantienen visibles
        for r in RT:
            yt=COL_Y+(r['n']-1)*COL_H
            if out_t>=r['t_num']:
                u=min(1,(out_t-r['t_num'])/0.2); lay=nums[r['n']]; lay2=scale_rgba(lay,0.7+0.3*eob(u)) if u<1 else lay
                blend(fr,lay2,COL_X+lay.shape[1]/2,yt+lay.shape[0]/2,min(1,u*1.8))
            if out_t>=r['t_name']:
                u=min(1,(out_t-r['t_name'])/0.25); lay=names[r['n']]
                blend(fr,lay,NAME_X+lay.shape[1]/2-16*(1-u),yt+14+lay.shape[0]/2,min(1,u*1.6))
        # subtítulos
        for lines,t0,t1,_,_ in caps:
            if t0<=out_t<t1:
                key=tuple(lines)
                if key not in cap_cache: cap_cache[key]=text_block(list(lines),shadow_a=SUB_SHADOW,halo=SUB_HALO,blur=SUB_BLUR)
                lay=cap_cache[key]; blend(fr,lay,540,SUB_TOP+lay.shape[0]//2-22)
        # tarjeta de Follow (arriba, últimos 1.85 s)
        ct=out_t-(OUT_DUR-1.85)
        if ct>=0:
            c=ct if ct<0.6 else ct+0.4; blend(fr,card_img(min(int(c*60),155)),540,CARD_Y)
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
            if test_frames is not None: cv2.imwrite(f"../work5/t_{k:04d}.jpg",bufB)
        if k%120==0: print("frame",k,"/",N,flush=True)
    for e in (eA,eB):
        if e: e.stdin.close(); e.wait()
if __name__=="__main__":
    plan=json.load(open("../work5/imgs/plan.json"))
    if sys.argv[1]=="test": main(None,None,plan,test_frames=[int(x) for x in sys.argv[2:]])
    else: main(sys.argv[1] if sys.argv[1]!="-" else None,sys.argv[2] if len(sys.argv)>2 and sys.argv[2]!="-" else None,plan)
