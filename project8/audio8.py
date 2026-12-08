import json,subprocess,numpy as np,soundfile as sf
from scipy import signal
from edl8 import *
import audiomix as A, music8
SR=48000
CH=("highpass=f=85,afftdn=nr=12:nf=-45:tn=1,"
    "equalizer=f=120:t=q:w=1:g=1.5,equalizer=f=250:t=q:w=1.2:g=-2,equalizer=f=3500:t=q:w=1.5:g=-2,equalizer=f=5500:t=q:w=1.2:g=-2,"
    "agate=threshold=0.012:ratio=2.2:attack=8:release=220:range=0.2,"
    "deesser=i=0.4:m=0.5:f=0.5,acompressor=threshold=-24dB:ratio=2:attack=15:release=160:makeup=2,alimiter=limit=0.8")
ev=json.load(open("../work8/special_events.json"))
def load():
    subprocess.run(["ffmpeg","-v","error","-y","-i","../material_special30k/selfie.mp4","-vn","-ac","1","-ar",str(SR),"-af",CH,"../work8/voice_clean.wav"],check=True)
    return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i","../work8/voice_clean.wav","-f","f32le","-ac","1","-"],capture_output=True).stdout,dtype=np.float32).copy()
def rms_db(x):
    h=int(0.02*SR); n=len(x)//h; r=np.sort(np.sqrt((x[:n*h].reshape(n,h)**2).mean(1)))[int(n*0.5):]; return 20*np.log10(np.sqrt(np.mean(r**2))+1e-9)
x=load(); N=int(TOTAL*SR); V=np.zeros(N,np.float32)
for n,a,b,s,e in ROWS:
    seg=x[int(a*SR):int(b*SR)].copy(); f=int(0.04*SR); seg[:f]*=np.linspace(0,1,f); seg[-f:]*=np.linspace(1,0,f)
    o=int(s*SR); V[o:o+len(seg)]+=seg[:N-o]
V*=10**((-22-rms_db(V[:N]))/20)
env=signal.sosfilt(signal.butter(2,6,'lp',fs=SR,output='sos'),np.abs(V)); d=np.clip(env/(np.percentile(env,95)+1e-9),0,1)
pad,pia=music8.layers(TOTAL+0.5); pad=pad[:N]; pia=pia[:N]
t=np.arange(N)/SR
g_pia=ss=np.clip((t-10.2)/1.5,0,1)                      # el piano entra con «gracias» (0:10.2)
M=pad*0.9+pia*g_pia
# crescendo suave hacia el 30 MIL y asentamiento
M*= (1+0.25*np.exp(-((t-12.0)/0.9)**2))
M=M/(np.sqrt(np.mean(M**2))+1e-9)*10**(-32/20)*(1-0.6*d)
fade=int(0.5*SR); M[-fade:]*=np.linspace(1,0,fade); M[:int(0.3*SR)]*=np.linspace(0,1,int(0.3*SR))
S=np.zeros(N,np.float32)
# acorde final de piano tras «vamos por más»
for nt in (48,55,64,72): A.add(S,music8.piano(nt,dur=2.0,vel=0.30)*10**(-20/20),54.45)
# crescendo corto hacia el reveal y golpe suave con destello
A.add(S,A.riser(0.9)*10**(-18/20),ev["T30"]-0.9); A.add(S,A.hit()*10**(-20/20),ev["T30"])
chime=(np.sin(2*np.pi*1568*np.arange(int(0.6*SR))/SR)*np.exp(-np.arange(int(0.6*SR))/SR/0.22)*0.5).astype(np.float32); A.add(S,chime*10**(-26/20),ev["T30"]+0.05)
A.add(S,A.pop()*10**(-24/20),ev["TFB"]); A.add(S,A.pop()*10**(-27/20),ev["TIG"])
for c in ev["chips"]: A.add(S,A.pop()*10**(-27/20),c)
A.add(S,A.pop()*10**(-22/20),ev["card"]); A.add(S,A.click()*10**(-24/20),ev["card"]+1.0)
out=V+M+S; sf.write("../work8/mix_raw.wav",out,SR)
subprocess.run(["ffmpeg","-v","error","-y","-i","../work8/mix_raw.wav","-af","loudnorm=I=-15:TP=-2:LRA=7,alimiter=limit=0.79","-ar","48000","-ac","2","../work8/final_audio.wav"],check=True)
r=subprocess.run(["ffmpeg","-i","../work8/final_audio.wav","-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr
print([l.strip() for l in r.splitlines() if "I:" in l or "Peak:" in l][-2:])
