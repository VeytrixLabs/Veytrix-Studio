"""Local OBS preview and single-cut renderer for Veytrix Studio."""
from studio import root, OUT, ff, run, music, effect, Voice, write, R, styles
from pathlib import Path
import subprocess, argparse, tempfile, time, re, uuid, json

def probe(src):
    log=subprocess.run([ff.get_ffmpeg_exe(),'-nostdin','-hide_banner','-i',str(src)],capture_output=True).stderr.decode(errors='replace')
    match=re.search(r'Duration: (\d+):(\d+):([\d.]+)',log)
    if not match or 'Video:' not in log:raise ValueError('No readable video duration. Stop recording in OBS first.')
    h,m,s=map(float,match.groups())
    return 3600*h+60*m+s,'Audio:' in log

def state(src):
    st=src.stat()
    return [st.st_size,st.st_mtime_ns]

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--folder',type=Path,default=Path('D:/OBS'))
    p.add_argument('--source',type=Path)
    p.add_argument('--preview',action='store_true')
    p.add_argument('--job',type=Path)
    p.add_argument('--start',type=float,default=0)
    p.add_argument('--seconds',type=float,default=30)
    p.add_argument('--shape',choices=['short','wide','square'],default='short')
    p.add_argument('--style',choices=list(styles),default='gaming')
    p.add_argument('--game',type=float,default=.16)
    p.add_argument('--bgm',type=float,default=.16)
    p.add_argument('--sfx',type=float,default=.23)
    a=p.parse_args()
    if a.job:
        info=json.loads((a.job/'source.json').read_text(encoding='utf8'))
        src=Path(info['path'])
        if state(src)!=info['state']:raise ValueError('Recording changed. Preview again.')
    elif a.source:src=a.source.resolve(strict=True)
    else:
        files=[f for f in a.folder.iterdir() if f.is_file() and f.suffix.lower() in {'.mkv','.mp4','.mov','.flv','.ts','.webm','.m4v'}]
        if not files:raise ValueError('No OBS recording found. Check --folder.')
        src=max(files,key=lambda f:f.stat().st_mtime_ns).resolve()
    stamp=state(src)
    time.sleep(1)
    if state(src)!=stamp:raise ValueError('File still changing. Stop OBS recording first.')
    duration,audio=probe(src)
    print('Source',src,'seconds',duration,'audio',audio)
    if a.preview:
        job=OUT/('obs-'+uuid.uuid4().hex[:8])
        job.mkdir()
        (job/'source.json').write_text(json.dumps(dict(path=str(src),state=stamp)),encoding='utf8')
        print('JOB',job)
        for i in range(8):
            t=max(0,min(duration-.15,duration*(i+.25)/8))
            file=job/f'{i+1}-{t:.2f}s.jpg'
            run('-ss',t,'-i',src,'-map','0:v:0','-frames:v','1','-vf','scale=480:-2','-q:v','4',file)
            if file.exists():print(file.name)
        return
    if not a.job:raise ValueError('Run --preview first, then use --job output/obs-... with voice.txt inside.')
    if not 0<=a.start<duration or not 1<=a.seconds<=600:raise ValueError('Check start and length (1-600 seconds).')
    if not all(0<=g<=1 for g in (a.game,a.sfx,a.bgm)):raise ValueError('Gain must be 0 to 1')
    d=min(duration-a.start,a.seconds)
    if d<1:raise ValueError('Less than one second left.')
    text=(a.job/'voice.txt').read_text(encoding='utf-8-sig').strip()
    if not text:raise ValueError('Write narration in voice.txt')
    v=Voice()
    speech=v.speak(text,speed=160)
    if len(speech)/R>d-.5:raise ValueError(f'Narration is {len(speech)/R:.1f}s. Shorten voice.txt to fit {d-.5:.1f}s.')
    w,h={'short':(720,1280),'wide':(1280,720),'square':(720,720)}[a.shape]
    vf=f'scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30,format=yuv420p'
    dest=OUT/('OBS-'+uuid.uuid4().hex[:8]+'.mp4')
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        tmp=Path(tmp)
        args=['-ss',a.start,'-t',d,'-i',src]
        filters=[]; names=[]
        if audio and a.game:
            filters.append(f'[0:a:0]volume={a.game}[game]')
            names.append('[game]')
        def add(arr,gain,delay):
            idx=(len(args)-6)//2+1
            path=tmp/f'{idx}.wav'
            write(path,arr)
            args.extend(['-i',path])
            tag=f'[layer{idx}]'
            filters.append(f'[{idx}:a]volume={gain},adelay={round(delay*1000)}:all=1{tag}')
            names.append(tag)
        add(speech,.94,.25)
        if a.bgm:add(music(a.style,d,17),a.bgm,0)
        if a.sfx:
            for name,at,length in [('whoosh',0,.65),('coin',d*.5,.45),('boom',max(0,d-.85),.8)]:
                add(effect(name,length,8),a.sfx,at)
        filters.append(''.join(names)+f'amix=inputs={len(names)}:duration=longest:normalize=0,alimiter=limit=0.93,apad[mix]')
        out=tmp/'render.mp4'
        run(*args,'-filter_complex',';'.join(filters),'-map','0:v:0','-map','[mix]','-vf',vf,'-t',d,'-c:v','libx264','-preset','veryfast','-threads','2','-crf','20','-c:a','aac','-ar','44100','-ac','2','-movflags','+faststart',out)
        actual,has_audio=probe(out)
        if not has_audio or abs(actual-d)>.3 or state(src)!=stamp:raise ValueError('Export verification failed. Check recording.')
        out.rename(dest)
        print('Saved',dest,'duration',actual)
if __name__=='__main__':
    try:main()
    except (OSError,ValueError,subprocess.CalledProcessError) as e:raise SystemExit(str(e))
