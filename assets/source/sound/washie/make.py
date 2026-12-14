"""Washie's song from the user's own recording (git-ignored, reference/audio/washie-user.wav): cut, its middle pause shortened, and the three tries made of it
(the game's is `bt`: each <how> copied to assets/sound/washie-<how>.mp3).    python make.py <recording.wav> <folder for the tries>
  bs: the recording as it is; bt: a younger, brighter man's (his pitch and mouth up a little); bu: a hum following its every pitch and swell, no words.
  how: alone, duet (hers with it), loud (her dash: quicker), head (hers, the first half, as if hummed)."""
import subprocess, sys
from pathlib import Path
import imageio_ffmpeg, numpy as np, soundfile as sf
from scipy import signal
H=Path(__file__).resolve().parent; OUT=Path(sys.argv[2]); FF=imageio_ffmpeg.get_ffmpeg_exe()
x,r=sf.read(sys.argv[1]); x=signal.sosfiltfilt(signal.butter(2,85,"hp",fs=r,output="sos"),x)
def cut(a,b,f0=.02,f1=.06):
    p=x[int(a*r):int(b*r)].copy(); i,j=int(f0*r),int(f1*r); p[:i]*=np.linspace(0,1,i); p[-j:]*=np.linspace(1,0,j); return p
GAP=.28; A,B=cut(.82,2.0),cut(2.56,3.9,.02,.15); line=np.concatenate([A,np.zeros(int(GAP*r)),B]); SECOND=(len(A)/r)+GAP
print("second half at",round(SECOND,2),"whole",round(len(line)/r,2))
# a gentle evening of its loudness (the quiet ends of the held syllables brought up)
def even(y,k=.45):
    e=np.sqrt(signal.sosfiltfilt(signal.butter(2,8,"lp",fs=r,output="sos"),y**2).clip(1e-9)); t=np.percentile(e,90); g=np.where(e>t*.06,(t/e.clip(t*.06))**k,1); return y*signal.sosfiltfilt(signal.butter(1,12,"lp",fs=r,output="sos"),g)
def ff(y,af):
    sf.write(OUT/"_i.wav",y,r); subprocess.run([FF,"-y","-loglevel","error","-i",str(OUT/"_i.wav"),"-af",af,"-ar",str(r),str(OUT/"_o.wav")],check=True); z,_=sf.read(OUT/"_o.wav"); return z
def shift(y,pitch,mouth,tempo=1):     # pitch times, the mouth's size times, quicker times
    return ff(y,f"rubberband=pitch={pitch/mouth:.4f}:formant=preserved:pitchq=quality:tempo={tempo/mouth:.4f},asetrate={int(r*mouth)},aresample={r}")
def rms(y,v): 
    a=y[np.abs(y)>np.abs(y).max()*.03]; y=y*v/np.sqrt((a**2).mean()); return y*min(1,.7/np.abs(y).max())
def mix(a,b,t): 
    n=max(len(a),len(b)+int(t*r)); z=np.zeros(n); z[:len(a)]+=a; z[int(t*r):int(t*r)+len(b)]+=b; return z
# The pitch of it, 10 ms a step, its gaps filled in a line; its loudness.
def contour(y):
    d=signal.resample_poly(y,1,3); q=r//3; w=int(.045*q); h=int(.01*q); P=[]
    for i in range(0,len(d)-w,h):
        s=d[i:i+w]*np.hanning(w); e=np.sqrt((s**2).mean()); s=s-s.mean(); a=np.correlate(s,s,"full")[w-1:]; n=np.correlate(np.hanning(w),np.hanning(w),"full")[w-1:]; a=a/(a[0]+1e-12)/(n/n[0]+1e-6)
        k=np.arange(int(q/290),int(q/150)); m=k[np.argmax(a[k])]; P.append((((i+w/2)/q),q/m if a[m]>.8 and e>.004 else np.nan,e))
    P=np.array(P); ok=~np.isnan(P[:,1]); f=np.interp(P[:,0],P[ok,0],signal.medfilt(P[ok,1],5)); return P[:,0],f,P[:,2]
def hum(y,k=1.):
    t,f,e=contour(even(y,.5)); T=np.arange(len(y))/r; f=np.interp(T,t,signal.savgol_filter(f,9,2))*k; e=np.interp(T,t,signal.savgol_filter(e,9,2)).clip(0)
    rng=np.random.default_rng(3); jit=signal.sosfilt(signal.butter(2,9,"lp",fs=r,output="sos"),rng.standard_normal(len(T)))*.12; ph=2*np.pi*np.cumsum(f*(1+.004*np.sin(2*np.pi*5.1*T)*(k>0)+.004*jit))/r
    z=np.zeros(len(T))
    for n in range(1,11):
        F=n*f; g=1/n**1.1*(1/(1+((F-260*k**.4)/140)**2)+.12/(1+((F-1050*k**.4)/220)**2)+.05/(1+((F-2200)/300)**2)); z+=g*np.sin(n*ph+n*.7)
    br=signal.sosfilt(signal.butter(2,[500,1800],"bp",fs=r,output="sos"),rng.standard_normal(len(T)))*.012
    e=e/e.max(); return (z+br)*np.clip(e,0,1)**.8
src=even(line); low=lambda y:signal.sosfiltfilt(signal.butter(2,650,"lp",fs=r,output="sos"),y)
hers=shift(src,1.62,1.17); first=int((SECOND-.25)*r)
fade=lambda y:y*np.concatenate([np.ones(len(y)-int(.1*r)),np.linspace(1,0,int(.1*r))])
for k,his,her in (("bs",src,hers),("bt",shift(src,1.17,1.07),hers),("bu",hum(line),hum(line,2))):
    sets={"alone":rms(his,.085),"duet":mix(rms(his,.08),rms(her,.055),.03),"loud":rms(shift(his,1.06,1,1.15),.12),"head":rms(fade((her if k=="bu" else low(her))[:first]),.03)}
    for how,y in sets.items(): sf.write(OUT/f"{k}-{how}.mp3",y,r); print(k,how,round(len(y)/r,2),"s peak",round(float(np.abs(y).max()),2))
for f in OUT.glob("_*.wav"): f.unlink()
