"""Conform original recordings at 48 kHz to the exact 4,140-frame edit.
Without the private session tracks, the final stereo mix can also be copied
losslessly from the delivered film with --from-film.
"""
from pathlib import Path
import argparse,json,math,os,re,subprocess,wave
import numpy as np
RATE=48000
LENGTH=138
HEAD=18
def smp(sec):return round(sec*RATE)

def inputs(root):
    found={}
    for p in root.glob('*.wav'):
        with wave.open(str(p)) as audio:
            secs=audio.getnframes()/audio.getframerate()
            if secs not in [18,25,120]:continue
            assert secs not in found and (audio.getframerate(),audio.getsampwidth(),audio.getnchannels())==(RATE,2,2)
            found[secs]=np.frombuffer(audio.readframes(audio.getnframes()),'<i2').astype('f').reshape((-1,2))/32768.
    assert set(found)=={18,25,120}
    return found[18],found[25],found[120]

def master(root,dest):
    ui,fx,score=inputs(root)
    bus=np.zeros((smp(LENGTH),2),dtype='f')
    def add(track,begin,end,at,gain,fade_in=.012,fade_out=.056,pan=0):
        x=track[smp(begin):smp(end)].copy()
        a,b=map(smp,(fade_in,fade_out))
        assert min(a,b)>0 and a+b<len(x)
        x[:a]*=np.sin(np.linspace(0.,math.pi*.5,a,dtype='f')[:,None])**2
        x[-b:]*=np.cos(np.linspace(0.,math.pi*.5,b,dtype='f')[:,None])**2
        if isinstance(gain,list):
            # Automation in dB, evaluated at each sample within the cue.
            for (a0,g0),(a1,g1) in zip(gain,gain[1:]):
                i,j=smp(a0),smp(a1)
                x[i:j]*=np.power(10,np.linspace(g0/20,g1/20,j-i,dtype='f',endpoint=False))[:,None]
        else:x*=10.**(gain/20.)
        x[:,0]*=(1.-pan)**.5
        x[:,1]*=(1.+pan)**.5
        bus[smp(at):smp(at)+len(x)]+=x
    # Opening. Preserve the recorded irregular cadence of the first 13 keys.
    add(ui,0,5.13,0,11.6)
    for at,anchor,gain,pan in [(5.36,7.94,11,-.16),(6.52,8.31,10,-.18),
            (7.61,7.94,11.2,-.03),(8.68,10.84,8,-.035),
            (9.96,10.47,8.2,.14),(11.51,10.84,10.5,.19)]:
        add(ui,anchor-.09,anchor+.175,at-.09,gain,pan=pan)
    add(ui,12.84,16.35,12.53,24.25)
    add(ui,17.01,18,16.27,20.15)
    add(fx,9.39,11.79,16.74,14.5,.27,.41)
    # The score follows the opening, exactly 120 seconds.
    add(score,0,120,HEAD,[(0,17),(6.8,15),(8.84,11),(9.95,1.15),(11.6,1),(15.,5.1),
        (20.,5.2),(24.5,3.8),(30.,1.4),(37.8,1.3),(39.5,-.4),(42.,-.7),(46.5,-1.4),(58.9,-1.3),
        (60.05,3.5),(65.,3.5),(70.,1.3),(74.7,-.6),(79.0,-1.6),(82,-1.7),(89.95,-2.0),
        (91.3,2.5),(95.,9.1),(99.6,9.4),(100.6,4.3),(104,3.2),(105.5,1.2),(110.,-.65),
        (113.4,.55),(115.,3.9),(117.,9.2),(120.,9.2)],.1,.39)
    def lower(a,b,speed):
        # Pitch-variant mechanical foley. Only sound effects use this resample.
        chunk=fx[smp(a):smp(b)]
        p=np.arange(len(chunk))
        v=np.arange(0,len(chunk),speed)
        return np.stack([np.interp(v,p,ch) for ch in chunk.T],axis=1).astype('f')
    # Additional recorded detail, synchronized to visible assembly contacts.
    def tick(n,at,level,pan=0):
        peak=(.15,1.11,2.14,3.10)[n]
        pre=(.123,.323,.34,.38)[n]
        rate=.78+.22*(.5+.5*math.sin(at*4.2))
        if 39<=at<46.4:rate*=.77
        dry=lower(peak-pre,peak+.49,rate)
        add(dry,0,len(dry)/RATE,at+HEAD-pre/rate,level,.016,.16,pan)
    def lock(at,level,pan=0):
        rate=.67 if at>90 else (.85 if at>38 else .98)
        clang=lower(4.65,8.41,rate)
        add(clang,0,len(clang)/RATE,at+HEAD-.59/rate,level,.2,.28,pan)
    def air(at,level):
        rate=.663+.297*(.5+.5*math.sin(at*3.88))
        sweep=lower(9.04,12.56,rate)
        i=1.22/rate
        if at in [16.7,36.35,53.5,82.48,114.49]:
            sweep=sweep[::-1]
            i=len(sweep)/RATE-i
        add(sweep,0,len(sweep)/RATE,at+HEAD-i,level-1.3,.28,.63,.12*math.sin(at*4.77))
    tick(0,1.29,-10)
    tick(3,1.67,-10,.1)
    air(3.5,10)
    for k,n in enumerate([2,0,1,3]):tick(n,4.26+.344*k,-12+k*.9,-.21+k*.125)
    air(7.3,12.6)
    tick(2,14.6,-9,-.12)
    air(16.7,13.3)
    tick(0,19.68,-9,.23)
    tick(3,20.73,-5.5,.17)
    tick(2,21.21,-5.5,.13)
    lock(21.78,-7,.07)
    air(24.84,12.2)
    lock(34.61,-6)
    air(36.35,16)
    tick(1,38.29,-5.5)
    lock(39.98,-5.3)
    # E01. The outermost small fittings are the last to move.
    for n,t,p in [(1,42.53,.15),(3,43.59,.17),(2,44.13,.08),(1,44.74,.14),(0,45.23,.08),(2,45.73,.06)]:
        tick(n,t,-3.1,p)
    lock(45.87,-1.2,.09)
    air(53.5,15.2)
    tick(0,57.5,-5.1)
    tick(1,57.91,-6.2)
    tick(2,58.34,-5.6)
    air(60,15.5)
    for n,t,p in [(0,62.14,-.05),(1,63.46,.07),(3,64.18,.05),(2,64.65,.03)]:
        tick(n,t,-9.35,p)
    air(64.98,14.5)
    # Flight and recovery. Leave room for the score's two full stops.
    lock(71.29,-9.5)
    add(fx,14.79,24.97,HEAD+73.98,-3.85,.49,1.5)
    sub=lower(15.69,22.7,.757)
    add(sub,0,len(sub)/RATE,HEAD+74.88,-8.7,1.3,1.85)
    air(82.48,16.4)
    add(fx,15.48,24.83,HEAD+91.58,-13.2,1.57,1.42)
    add(fx,15.72,24.96,HEAD+99.64,-2.56,.57,1.07)
    sub=lower(16.15,22.25,.697)
    add(sub,0,len(sub)/RATE,HEAD+98.9,-9.55,1.52,1.92)
    lock(102.5+131/30,4.30,.08)
    air(110.55,15.7)
    air(114.49,10.4)
    print('Peak before mastering, dBFS:',round(20*math.log10(float(np.max(np.abs(bus)))),2))
    assert np.max(np.abs(bus))<.99
    with wave.open(str(dest),'wb') as stream:
        stream.setparams((2,2,RATE,0,'NONE','not compressed'))
        stream.writeframes(np.rint(32767*bus).astype('<i2').tobytes())
def finish(args):
    out=args.out
    out.mkdir(parents=True,exist_ok=True)
    wav=out/'Premix.wav'
    encoded=out/'Stereo.m4a'
    def run(path,*ops):
        proc=subprocess.run([args.ffmpeg,'-nostdin','-hide_banner','-n','-v','info','-i',str(path),*ops],
            stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,text=True,errors='replace')
        if proc.returncode:raise ValueError(proc.stderr[-650:])
        return proc.stderr
    if args.from_film:
        run(args.from_film,'-map','0:a:0','-c','copy','-map_metadata','-1','-map_chapters','-1',str(encoded))
    else:
        master(args.input,wav)
        filter_='loudnorm=I=-16:TP=-1.95:LRA=16:print_format=json'
        def measure(path):
            raw=run(path,'-af',filter_,'-f','null','-')
            return json.loads(re.findall(r'{[^{}]+}',raw)[-1])
        first=measure(wav)
        level=filter_+(':measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:'
            'measured_thresh={input_thresh}:offset={target_offset}:linear=true').format(**first)
        raw=run(wav,'-af',level+',aresample=48000','-ac','2','-ar','48000','-c:a','aac','-b:a','288k',
            '-movflags','+faststart',str(encoded))
        second=json.loads(re.findall(r'{[^{}]+}',raw)[-1])
        last=measure(encoded)
        (out/'loudness.json').write_text(json.dumps([first,second,last],indent=2),encoding='utf-8')
        print('Mix before mastering',first)
        print('Mastering pass',second)
        print('Decoded AAC',last)
        assert abs(float(last['input_i'])+16)<1.25 and float(last['input_tp'])<-.8

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--ffmpeg',default=os.environ.get('FFMPEG','ffmpeg'))
    p.add_argument('--out',type=Path,required=True)
    src=p.add_mutually_exclusive_group(required=True)
    src.add_argument('--input',type=Path)
    src.add_argument('--from-film',type=Path)
    finish(p.parse_args())
