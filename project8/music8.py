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
def layers(dur,bpm=66):
    """(pad+bajo, arpegio de piano) por separado, ambos con reverb"""
    L=int(dur*SR)+4*SR; bp=np.zeros(L,np.float32); ba=np.zeros(L,np.float32); beat=60/bpm; bar=4*beat
    prog=[([48,55,59,64,67],[60,64,67,71,74]),([45,52,55,60,64],[57,60,64,67,71]),([41,48,52,57,60],[53,57,60,64,67]),([43,50,53,57,60],[55,59,62,64,69])]
    for b in range(int(dur/bar)+2):
        low,hi=prog[b%4]; t0=b*bar; i=int(t0*SR)
        addto(bp,pad(low,bar+1.8),i); addto(bp,piano(low[0]-12,dur=bar+0.5,vel=0.35),i)
        for s_,k in enumerate([0,2,4,2,3,2,1,2]):
            if s_%2==1 and rng.random()<0.3: continue
            addto(ba,piano(hi[k%len(hi)],vel=0.30+0.12*rng.random()+(0.08 if s_==0 else 0)),int((t0+s_*beat/2)*SR))
    lp=signal.butter(2,6500,'lp',fs=SR,output='sos')
    out=[signal.sosfilt(lp,reverb(x[:int(dur*SR)],wet=0.38,rt=2.2)).astype(np.float32) for x in (bp,ba)]
    return out
