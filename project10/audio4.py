"""Audio del monólogo: misma cadena de voz, música, riser y SFX que los videos anteriores."""
import json,subprocess,numpy as np,soundfile as sf,sys
from scipy import signal
from edl4 import *
import audiomix as A       # riser / hit / pops (mismos que antes)
import music5
SR=48000
CH=("highpass=f=85,afftdn=nr=12:nf=-45:tn=1,"
    "equalizer=f=120:t=q:w=1:g=1.5,equalizer=f=250:t=q:w=1.2:g=-2,equalizer=f=3500:t=q:w=1.5:g=-2,equalizer=f=5500:t=q:w=1.2:g=-2,"
    "agate=threshold=0.012:ratio=2.2:attack=8:release=220:range=0.2,"
    "deesser=i=0.4:m=0.5:f=0.5,acompressor=threshold=-24dB:ratio=2:attack=15:release=160:makeup=2,alimiter=limit=0.8")
def load(take):
    out=f"../work10/voice_{take}.wav"
    subprocess.run(["ffmpeg","-v","error","-y","-i",f"../material_original_4/clip_{take}.mp4","-vn","-ac","1","-ar",str(SR),"-af",CH,out],check=True)
    return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",out,"-f","f32le","-ac","1","-"],capture_output=True).stdout,dtype=np.float32).copy()
def speech_rms_db(x):
    h=int(0.02*SR); n=len(x)//h; r=np.sqrt((x[:n*h].reshape(n,h)**2).mean(1)); r=np.sort(r)[int(n*0.5):]
    return 20*np.log10(np.sqrt(np.mean(r**2))+1e-9)
def build_voice():
    m,tot=edit_time_map(); N=int(tot*SR)+SR; mix=np.zeros(N,np.float32); cache={}
    for te0,te1,take,a in m:
        if take not in cache: cache[take]=load(take)
        seg=cache[take][int(a*SR):int((a+(te1-te0))*SR)].copy()
        g=-22-speech_rms_db(seg); seg*=10**(g/20)
        f=int(0.04*SR); seg[:f]*=np.linspace(0,1,f); seg[-f:]*=np.linspace(1,0,f)
        o=int(te0*SR); mix[o:o+len(seg)]+=seg
    return mix[:int(tot*SR)],tot
def main(OUT_DUR,card_t0):
    v,tot=build_voice(); sf.write("../work10/voice_edit.wav",v,SR)
    subprocess.run(["ffmpeg","-v","error","-y","-i","../work10/voice_edit.wav","-af","atempo=1.1","../work10/voice_fast.wav"],check=True)
    vf,_=sf.read("../work10/voice_fast.wav"); vf=vf.astype(np.float32)
    N=int(OUT_DUR*SR); V=np.zeros(N,np.float32); V[:min(N,len(vf))]=vf[:N]
    e=signal.sosfilt(signal.butter(2,6,'lp',fs=SR,output='sos'),np.abs(V)); d=np.clip(e/(np.percentile(e,95)+1e-9),0,1); duck=1-0.6*d
    M=music5.music(OUT_DUR+0.5)[:N]
    M=M/(np.sqrt(np.mean(M**2))+1e-9)*10**(-32/20)*(1-0.6*d)      # ~10 dB bajo la voz, y baja más mientras Raúl habla
    fade=int(0.35*SR); M[-fade:]*=np.linspace(1,0,fade); M[:int(0.05*SR)]*=np.linspace(0,1,int(0.05*SR))
    S=np.zeros(N,np.float32)
    A.add(S,A.pop()*10**(-22/20),card_t0); A.add(S,A.click()*10**(-24/20),card_t0+1.0)
    def swish(dur=0.5):
        n=int(dur*SR); t=np.arange(n)/SR; nz=np.random.default_rng(5).standard_normal(n); out=np.zeros(n)
        for i in range(0,n,480):
            fc=900*(5.0)**(i/n); sos=signal.butter(2,[fc,min(fc*1.8,18000)],'bp',fs=SR,output='sos'); out[i:i+480]=signal.sosfilt(sos,nz[max(0,i-480):i+480])[-len(out[i:i+480]):]
        e=np.sin(np.pi*np.clip(t/dur,0,1))**2
        chime=np.sin(2*np.pi*1568*t)*np.exp(-t/0.18)*0.35+np.sin(2*np.pi*2349*t)*np.exp(-t/0.12)*0.15
        return ((out*e*1.6+chime)*0.6).astype(np.float32)
    for t in json.load(open("../work10/name_events.json")): A.add(S,swish()*10**(-25/20),t-0.02)   # luz + sonido suave al aparecer cada nombre
    out=V+M+S
    sf.write("../work10/mix_raw.wav",out,SR)
    subprocess.run(["ffmpeg","-v","error","-y","-i","../work10/mix_raw.wav","-af","loudnorm=I=-15:TP=-2:LRA=7,alimiter=limit=0.79","-ar","48000","-ac","2","../work10/final_audio.wav"],check=True)
    # versión B: + pops de imágenes
    fa,_=sf.read("../work10/final_audio.wav"); fa=fa.astype(np.float32)
    S2=np.zeros(len(fa),np.float32)
    for s in json.load(open("../work10/image_schedule.json")): A.add(S2,A.pop()*10**(-27/20),s['t0']+0.02)
    fb=fa+S2[:,None]; print("pico B",20*np.log10(np.abs(fb).max()))
    sf.write("../work10/final_audio_B.wav",fb,SR)
    for f in ("final_audio","final_audio_B"):
        r=subprocess.run(["ffmpeg","-i",f"../work10/{f}.wav","-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr
        print(f,[l.strip() for l in r.splitlines() if "I:" in l or "Peak:" in l][-2:])
if __name__=="__main__":
    OUT_DUR=float(sys.argv[1]); main(OUT_DUR,OUT_DUR-1.85)
