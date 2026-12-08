"""Pista instrumental elegante, tempo tranquilo (66 BPM): pad cálido + piano suave con reverb. Sin batería."""
import numpy as np
from scipy import signal
SR=48000
rng=np.random.default_rng(11)
def midi(n): return 440*2**((n-69)/12)
def env(n,att,dec,sus=0.0):
    t=np.arange(n)/SR; return np.minimum(1,t/att)*np.exp(-t/dec)
def piano(note,dur=2.6,vel=0.5):
    n=int(dur*SR); t=np.arange(n)/SR; f=midi(note)
    y=np.sin(2*np.pi*f*t)+0.45*np.sin(2*np.pi*2*f*t+0.3)*np.exp(-t/0.9)+0.2*np.sin(2*np.pi*3*f*t)*np.exp(-t/0.5)+0.08*np.sin(2*np.pi*4.01*f*t)*np.exp(-t/0.3)
    e=np.minimum(1,t/0.006)*np.exp(-t/(0.55+ (84-note)*0.012))
    return (y*e*vel).astype(np.float32)
def pad(notes,dur,vel=0.05):
    n=int(dur*SR); t=np.arange(n)/SR; y=np.zeros(n)
    for m in notes:
        f=midi(m)
        for det in (-0.07,0.07):
            ff=f*2**(det/12); y+=np.sin(2*np.pi*ff*t)+0.25*np.sin(2*np.pi*2*ff*t)
    e=np.minimum(1,t/1.4)*np.minimum(1,(dur-t)/1.6)
    return (y*e*vel/len(notes)).astype(np.float32)
def reverb(x,wet=0.35,rt=2.0):
    n=int(rt*SR); ir=rng.standard_normal(n)*np.exp(-np.arange(n)/SR/(rt/4.5))
    ir=signal.sosfilt(signal.butter(2,4500,'lp',fs=SR,output='sos'),ir); ir[:int(0.02*SR)]*=np.linspace(0,1,int(0.02*SR)); ir/=np.sqrt((ir**2).sum())
    w=signal.fftconvolve(x,ir)[:len(x)]
    return ((1-wet)*x+wet*w*1.6).astype(np.float32)
def addto(buf,x,j):
    n=min(len(x),len(buf)-j)
    if n>0 and j>=0: buf[j:j+n]+=x[:n]
def music(dur,bpm=66):
    buf=np.zeros(int(dur*SR)+4*SR,np.float32); beat=60/bpm; bar=4*beat
    prog=[([48,55,59,64,67],[60,64,67,71,74]),   # Cmaj9
          ([45,52,55,60,64],[57,60,64,67,71]),   # Am9
          ([41,48,52,57,60],[53,57,60,64,67]),   # Fmaj9
          ([43,50,53,57,60],[55,59,62,64,69])]   # G6/9
    nb=int(dur/bar)+2
    for b in range(nb):
        low,hi=prog[b%4]; t0=b*bar
        p=pad(low,bar+1.8); i=int(t0*SR); addto(buf,p,i)
        bass=piano(low[0]-12,dur=bar+0.5,vel=0.35); addto(buf,bass,i)
        pattern=[0,2,4,2,3,2,1,2]                      # arpeggio sobrio, una nota por corchea
        for s,k in enumerate(pattern):
            if s%2==1 and rng.random()<0.3: continue   # algo de respiración
            v=0.30+0.12*rng.random()+(0.08 if s==0 else 0)
            nt=piano(hi[k%len(hi)],vel=v); addto(buf,nt,int((t0+s*beat/2)*SR))
    buf=reverb(buf[:int(dur*SR)],wet=0.38,rt=2.2)
    buf=signal.sosfilt(signal.butter(2,6500,'lp',fs=SR,output='sos'),buf).astype(np.float32)
    return buf
