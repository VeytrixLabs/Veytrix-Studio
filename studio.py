"""Veytrix Studio • offline media tools"""
from pathlib import Path
import ctypes as c, os, wave, subprocess, argparse, math, tempfile, re
import numpy as np
import imageio_ffmpeg as ff
import espeakng_loader as engine

R=22050
TAU=2*np.pi
root=Path(__file__).resolve().parent
OUT=root/'output'
OUT.mkdir(exist_ok=True)
def clock(seconds):
    return np.arange(round(seconds*R))/R

def normal(a):
    return a/max(.00001,np.max(np.abs(a)))

def write(path,a):
    with wave.open(str(path),'wb') as w:
        w.setparams((1,2,R,0,'NONE','PCM'))
        w.writeframes((normal(a)*28800).astype('<i2').tobytes())

class Voice:
    def __init__(self):
        lib=self.lib=c.CDLL(str(engine.get_library_path()))
        rate=lib.espeak_Initialize(2,0,os.fsencode(Path(engine.get_data_path()).parent),0)
        if rate!=R: raise RuntimeError('eSpeak data unavailable')
        @c.CFUNCTYPE(c.c_int,c.c_void_p,c.c_int,c.c_void_p)
        def receive(ptr,n,events):
            if ptr and n:self.data.append(c.string_at(ptr,2*n))
            return 0
        self.callback=receive
        lib.espeak_SetSynthCallback(receive)

    def speak(self,text,lang='auto',speed=155):
        if lang=='auto':lang='hi' if re.search('[\u0900-\u097f]',text) else 'en-us'
        if self.lib.espeak_SetVoiceByName(lang.encode()):raise ValueError('Voice missing '+lang)
        self.lib.espeak_SetParameter(1,speed,0)
        self.data=[]
        b=text.encode('utf8')
        if self.lib.espeak_Synth(b,c.c_size_t(len(b)+1),0,1,0,1,None,None) or not self.data:
            raise ValueError('Could not synthesize text')
        a=np.frombuffer(b''.join(self.data),dtype='<i2').astype(float)
        idx=np.flatnonzero(abs(a)>40)
        if not len(idx):raise ValueError('Enter pronounceable words')
        return normal(a[max(0,idx[0]-180):idx[-1]+400])

def vocode(a,f,d):
    # Transfer a word's spectral envelope onto a pitched harmonic carrier.
    t=clock(d)
    n=768
    hop=192
    window=np.hanning(n)
    phase=TAU*f*t+.13*np.sin(TAU*5*t)
    carrier=sum(np.sin(i*phase)/i**.48 for i in range(1,min(60,int(9500/f))))
    source=np.pad(a,n//2)
    carrier=np.pad(carrier,n//2)
    result=np.zeros_like(carrier)
    bands=np.arange(0,n//2+1,8)
    for j in range(0,len(t),hop):
        k=int(j*len(a)/len(t))
        spec=abs(np.fft.rfft(source[k:k+n]*window))[:-1]
        env=np.sqrt(np.mean(spec.reshape(-1,8)**2,axis=1))
        filt=np.interp(np.arange(n//2+1),bands[:-1]+4,env)
        frame=np.fft.rfft(carrier[j:j+n]*window)
        result[j:j+n]+=np.fft.irfft(frame*filt)*window
    dry=np.interp(t/d,np.arange(len(a))/len(a),a)
    return normal(result[n//2:][:len(t)])*.82+dry*.18

effects='whoosh boom click coin laser rain riser jump error bell'.split()
def effect(kind,d,seed):
    t=clock(d); u=t/d
    noise=np.random.default_rng(seed).normal(size=len(t))
    tone=lambda f:np.sin(TAU*f*t)
    if kind=='whoosh':a=np.convolve(noise,np.ones(9)/3,'same')*np.sin(np.pi*u)**3+.18*tone(220+400*u)
    elif kind=='boom':a=(tone(40)+tone(44)+.7*noise*np.exp(-15*t))*np.exp(-5*u)
    elif kind=='click':a=(noise+tone(1700))*np.exp(-95*t)
    elif kind=='coin':a=tone(988)*np.exp(-25*u)+np.sin(TAU*1319*t)*np.exp(-5*abs(u-.16))*(u>.16)
    elif kind=='laser':a=np.sin(TAU*1800*d*(1-np.exp(-6*u))/6)*np.exp(-4*u)
    elif kind=='rain':a=.26*noise+np.convolve(noise,np.ones(30)/8,'same')
    elif kind=='riser':a=(tone(90+540*u)+noise*.36)*u**2
    elif kind=='jump':a=tone(240+390*u)*np.sin(np.pi*u)
    elif kind=='error':a=np.tanh(4*tone(155-35*u))*np.sin(2*np.pi*u)**2
    else:a=(tone(660)+.52*tone(1324)+.22*tone(1988))*np.exp(-5*u)
    return normal(a*np.minimum(1,np.minimum(t*450,(d-t)*35)))

styles={'relax':(76,[0,7,9,5]),'lofi':(88,[9,5,0,7]),'gaming':(126,[9,5,7,2]),'pop':(110,[0,7,9,5])}
def music(style,seconds,seed,lyrics='',bpm=None):
    tempo,chords=styles[style]
    beat=60/(bpm or tempo)
    words=lyrics.split()
    if words:
        voice=Voice()
        seconds=max(seconds,(math.ceil(len(words)/4)+2)*4*beat)
    if seconds>600:raise ValueError('Split song into shorter sections')
    mix=np.zeros(round(seconds*R))
    rng=np.random.default_rng(seed)
    def add(start,a):
        i=round(start*R)
        if i<len(mix):mix[i:i+len(a)]+=a[:len(mix)-i]
    hz=lambda midi:440*2**((midi-69)/12)
    def note(start,midi,d,vol,soft=False):
        f=hz(midi); t=clock(d)
        p=TAU*f*t
        a=np.sin(p)+.22*np.sin(2.001*p)+.08*np.sin(3*p)
        env=np.minimum(1,t/(.11 if soft else .008))*np.minimum(1,(d-t)/.09)
        add(start,a*env*vol*np.exp(-(1 if soft else 4)*t/d))
    motif=rng.choice([0,1,2,3],8)
    for bar in range(math.ceil(seconds/(4*beat))):
        b=bar*4*beat
        key=chords[bar%4]
        scale=[48+key,48+key+(3 if key in (2,9) else 4),55+key,60+key]
        for m in scale[:3]: note(b,m,4.2*beat,.102,True)
        for j in range(8):
            s=b+j*beat/2
            if j in (0,4): note(s,scale[0]-12,1.97*beat,.29)
            if j%2==0 or style=='gaming':
                note(s,scale[motif[(j+bar%2)%8]]+12,beat*1.4,.09 if words else .19)
            if style!='relax':
                t=clock(.23)
                if j in ([0,4,6] if style=='lofi' else [0,2,4,6]):
                    add(s,.54*np.sin(TAU*(50*t+2*(1-np.exp(-48*t))))*np.exp(-16*t))
                noise=rng.normal(size=len(t))
                if j in (2,6):add(s,.135*noise*np.exp(-24*t))
                add(s,.037*np.diff(noise,prepend=0)*np.exp(-66*t))
            if words and j%2==0 and 0<=4*(bar-1)+j//2<len(words):
                word=words[4*(bar-1)+j//2]
                v=vocode(voice.speak(word),hz(scale[motif[j]]),beat*.94)
                add(s,v*.84); add(s+beat*.75,v*.14)
    fade=min(R,len(mix)//5)
    mix[-fade:]*=np.linspace(1,0,fade)
    return np.tanh(mix)

def run(*args):
    subprocess.run([ff.get_ffmpeg_exe(),'-nostdin','-hide_banner','-loglevel','error','-n',*map(str,args)],check=True)

def video(clips,dest,shape,start=0,length=None,tracks=(),mute=False):
    w,h={'short':(720,1280),'wide':(1280,720),'square':(720,720)}[shape]
    vf=f'scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30,format=yuv420p'
    with tempfile.TemporaryDirectory() as temp:
        folder=Path(temp)
        files=[]
        for i,path in enumerate(clips):
            path=Path(path).resolve(strict=True)
            probe=subprocess.run([ff.get_ffmpeg_exe(),'-hide_banner','-i',str(path)],capture_output=True)
            audio=b'Audio:' in probe.stderr and not mute
            part=folder/f'clip{i}.mp4'
            files.append("file '"+part.name+"'")
            run('-ss',start,'-i',path,'-f','lavfi','-i','anullsrc=r=44100:cl=stereo',
                '-map','0:v:0','-map','0:a:0' if audio else '1:a:0','-vf',vf,
                '-af','apad','-shortest',*(['-t',length] if length else []),
                '-c:v','libx264','-preset','veryfast','-crf','20','-threads','2',
                '-c:a','aac','-ar','44100','-ac','2',part)
        listing=folder/'list.txt'
        listing.write_text('\n'.join(files),encoding='ascii')
        args=['-f','concat','-safe','1','-i',listing]
        filters=[]; names='[0:a]'
        for i,(path,gain,delay) in enumerate(tracks,1):
            args+=['-i',Path(path).resolve(strict=True)]
            filters.append(f'[{i}:a]volume={float(gain)},adelay={int(1000*float(delay))}:all=1[a{i}]')
            names+=f'[a{i}]'
        if tracks:
            filters.append(names+f'amix=inputs={len(tracks)+1}:duration=first:normalize=0,alimiter=limit=0.94[out]')
            args+=['-filter_complex',';'.join(filters),'-map','0:v','-map','[out]','-c:a','aac']
        else:args+=['-c:a','copy']
        run(*args,'-c:v','copy','-movflags','+faststart',dest)

def main():
    parser=argparse.ArgumentParser()
    sub=parser.add_subparsers(dest='task',required=True)
    for cmd in ('voice','song','sfx','video','test'):
        p=sub.add_parser(cmd)
        if cmd=='test':continue
        p.add_argument('-o',default=cmd)
        if cmd in ('voice','song'):p.add_argument('--text',type=Path,required=cmd=='voice')
        if cmd in ('song','sfx'):
            p.add_argument('--seconds',type=float,default=24 if cmd=='song' else 1)
            p.add_argument('--seed',type=int,default=7)
        if cmd=='voice':
            p.add_argument('--lang',choices=['auto','hi','en-us'],default='auto')
            p.add_argument('--speed',type=int,default=155)
        if cmd=='song':
            p.add_argument('--style',choices=list(styles),default='pop')
            p.add_argument('--bpm',type=int)
        if cmd=='sfx':p.add_argument('kind',choices=effects)
        if cmd=='video':
            p.add_argument('clips',nargs='+')
            p.add_argument('--shape',choices=['wide','short','square'],default='wide')
            p.add_argument('--start',type=float,default=0)
            p.add_argument('--length',type=float)
            p.add_argument('--mute',action='store_true')
            p.add_argument('--track',action='append',nargs=3,default=[],metavar=('AUDIO','GAIN','DELAY_SECONDS'))
    a=parser.parse_args()
    if a.task=='test':
        v=Voice()
        for text in ('Hello','नमस्ते'):assert len(v.speak(text))>500
        for fx in effects:assert np.isfinite(effect(fx,.25,1)).all()
        assert np.max(abs(music('pop',6,1,'Hello')))>0
        with tempfile.TemporaryDirectory() as t:
            f=Path(t)/'src.mp4'
            run('-f','lavfi','-i','color=c=blue:s=320x180:d=0.6','-c:v','libx264',f)
            video([f],Path(t)/'render.mp4','wide')
        print('PASS - Hindi / English, song, 10 SFX, video')
        return
    if not re.fullmatch('[a-zA-Z0-9_-]+',a.o):parser.error('Use a simple output name without extension')
    dest=OUT/(a.o+('.mp4' if a.task=='video' else '.wav'))
    i=1
    while dest.exists():
        dest=dest.with_name(f'{a.o}_{i}'+dest.suffix); i+=1
    text=a.text.read_text(encoding='utf-8-sig').strip() if getattr(a,'text',None) else ''
    if hasattr(a,'seconds') and not .05<=a.seconds<=(60 if a.task=='sfx' else 600):parser.error('Check duration')
    if a.task=='song':
        if a.bpm and not 50<=a.bpm<=180:parser.error('BPM 50-180')
        write(dest,music(a.style,a.seconds,a.seed,text,a.bpm))
    elif a.task=='voice':write(dest,Voice().speak(text,a.lang,a.speed))
    elif a.task=='sfx':write(dest,effect(a.kind,a.seconds,a.seed))
    else:video(a.clips,dest,a.shape,a.start,a.length,a.track,a.mute)
    print(dest)
if __name__=='__main__':main()
