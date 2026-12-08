import cv2,numpy as np,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H=1080,1920
FB="../assets/fonts/Poppins-Bold.ttf"; FX="../assets/fonts/Poppins-ExtraBold.ttf"; YEL=(0xFF,0xD7,0x21)
def soft(lines,size,fill=(255,255,255),font=FX,pad=24,lh=1.1,sh=0.6,blur=7,off=(0,4),color_shadow=True):
    f=ImageFont.truetype(font,size); asc,desc=f.getmetrics(); step=int(size*lh); ws=[f.getlength(l) for l in lines]
    w=int(max(ws))+2*pad; h=step*(len(lines)-1)+asc+desc+2*pad
    s=Image.new("RGBA",(w,h),(0,0,0,0)); g=Image.new("RGBA",(w,h),(0,0,0,0)); ds=ImageDraw.Draw(s); dg=ImageDraw.Draw(g)
    for i,(l,lw) in enumerate(zip(lines,ws)):
        x=(w-lw)/2; ds.text((x+off[0],pad+i*step+off[1]),l,font=f,fill=(0,0,0,int(255*sh))); dg.text((x,pad+i*step),l,font=f,fill=fill+(255,))
    return Image.alpha_composite(s.filter(ImageFilter.GaussianBlur(blur)),g)
def card(path,w,h=None,r=26,crop=None):
    im=Image.open(path).convert("RGB")
    if crop: im=im.crop(crop)
    if h is None: h=int(w*im.height/im.width)
    im=im.resize((w,h),Image.LANCZOS); pad=26; c=Image.new("RGBA",(w+2*pad,h+2*pad),(0,0,0,0))
    m=Image.new("L",(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),r,fill=255)
    sh=Image.new("RGBA",c.size,(0,0,0,0)); sm=Image.new("L",c.size,0); sm.paste(m,(pad,pad+6)); sh.putalpha(sm.point(lambda v:int(v*0.45))); sh=sh.filter(ImageFilter.GaussianBlur(9))
    c=Image.alpha_composite(c,sh); t=im.convert("RGBA"); t.putalpha(m); c.alpha_composite(t,(pad,pad)); return c
def put(base,layer,cx,cy):
    base.alpha_composite(layer,(int(cx-layer.width/2),int(cy-layer.height/2)))
def frame(t):
    p=subprocess.run(["ffmpeg","-v","error","-ss",str(t),"-i","../material_special30k/selfie.mp4","-frames:v","1","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True)
    return Image.fromarray(np.frombuffer(p.stdout,np.uint8).reshape(H,W,3)).convert("RGBA")
def sub(base,lines,y=1215):
    put(base,soft(lines,56,YEL,font=FB,pad=22,sh=0.7,blur=3),540,y)
def panel(src_t,fn):
    b=frame(src_t); fn(b); return b.convert("RGB")
FBc="../material_special30k/IMG_9172.png"; IGc="../material_special30k/IMG_9182.png"
def p1(b): put(b,soft(["UN VIDEO DIFERENTE"],66,pad=24),540,1330); sub(b,["HOY QUIERO HACER UN VIDEO","UN POCO DIFERENTE"],1215)
def p2(b): sub(b,["HOY SIMPLEMENTE QUIERO","DARTE LAS GRACIAS"],1215)
def p3(b): put(b,soft(["30 MIL"],250,pad=30,blur=10,sh=0.65),540,1250)
def p4(b): put(b,card(FBc,520),540,1235); 
def p5(b):
    put(b,card(FBc,430),540,1180); put(b,card(IGc,600,crop=(360,280,1170,400),r=18),540,1500)   # recorte "1,008 publicaciones / 16.4 mil seguidores / 425 seguidos"
def p6(b): sub(b,["DESPUÉS DE 17 AÑOS DEDICÁNDOME","A LA ASESORÍA PATRIMONIAL,"],1215)
def p7(b):
    put(b,soft(["QUIENES VEN MIS VIDEOS"],44,font=FX,pad=18,blur=5),540,1130); put(b,soft(["QUIENES LO COMPARTEN"],44,font=FX,pad=18,blur=5),540,1205)
    put(b,soft(["QUIENES ME HACEN PREGUNTAS"],44,font=FX,pad=18,blur=5),540,1280); put(b,soft(["QUIENES ME CUESTIONAN"],44,font=FX,pad=18,blur=5),540,1355)
def p8(b):
    sub(b,["Y VAMOS POR MÁS"],1215)
    im=cv2.imread("../work/card_clean/c_111.png",cv2.IMREAD_UNCHANGED)[70:200,95:450]; im=cv2.resize(im,None,fx=2.35,fy=2.35,interpolation=cv2.INTER_CUBIC)
    put(b,Image.fromarray(np.dstack([im[:,:,2],im[:,:,1],im[:,:,0],im[:,:,3]])),540,1440)
P=[(3.5,p1,"0:00.1 · UN VIDEO DIFERENTE","Gancho. Título (texto en pantalla) en la zona de subtítulos; sombra suave, sin trazo."),
   (13.4,p2,"0:10.2 · «gracias»","Giro. Solo subtítulos. Pausa de 0.4 s antes de «gracias»."),
   (15.5,p3,"0:12.0 · «30 MIL»","REVELACIÓN en la palabra «30»: número grande, destello y golpe suave."),
   (16.8,p4,"0:13.4 · «Facebook»","Entra IMG_9172 (tarjeta de Facebook) en el mismo lugar."),
   (18.3,p5,"0:14.8 · «16 mil en Instagram»","Recorte de IMG_9182 (Instagram: 16.4 mil), etiqueta pequeña. Cara libre."),
   (28.7,p6,"0:24.9 · «17 años»","Tramo de propósito: subtítulos normales, sin gráficos."),
   (51.8,p7,"0:46.0 · «quienes me cuestionan»","Lista de gratitud: una etiqueta por cada «a quienes…» (máx. 2 renglones)."),
   (60.8,p8,"0:54.6 · «vamos por más»","Cierre: Follow de Raúl abajo y grande. Termina antes de que alcance la cámara.")]
cells=[];S=0.36; Wc,Hc=int(W*S),int(H*S)
fnt=ImageFont.truetype(FB,21); fs=ImageFont.truetype("../assets/fonts/Poppins-Bold.ttf",16)
def wrap(t,f,mw):
    out=[];cur=""
    for w in t.split():
        x=(cur+" "+w).strip()
        if f.getlength(x)<=mw: cur=x
        else: out.append(cur); cur=w
    return out+[cur]
for i,(t,fn,title,desc) in enumerate(P):
    im=panel(t,fn).resize((Wc,Hc),Image.LANCZOS); cv=Image.new("RGB",(Wc+20,Hc+104),(18,18,22)); cv.paste(im,(10,8))
    d=ImageDraw.Draw(cv); d.text((12,Hc+14),f"{i+1}. {title}",font=fnt,fill=(255,215,33))
    for j,l in enumerate(wrap(desc,fs,Wc-4)[:3]): d.text((12,Hc+46+j*20),l,font=fs,fill=(225,225,230))
    cells.append(cv)
rows=[np.hstack([np.array(c) for c in cells[:4]]),np.hstack([np.array(c) for c in cells[4:]])]
Image.fromarray(np.vstack(rows)).save("../work8/storyboard_30k.png"); print(Image.open("../work8/storyboard_30k.png").size)
