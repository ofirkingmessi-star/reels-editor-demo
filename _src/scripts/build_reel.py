import subprocess, os
U='/mnt/user-data/uploads/'
C={'nails':U+'3997850-uhd_2160_4096_25fps.mp4','bakery':U+'d6e12e64-5930359-uhd_2160_3840_30fps.mp4',
 'coffee':U+'daba23d3-14364305-hd_1080_1920_25fps.mp4','gym':U+'e18b28bb-15079561_1080_1920_30fps.mp4',
 'cloth':U+'8387360-uhd_2160_4096_25fps.mp4','chef':U+'4253335-uhd_2160_4096_25fps.mp4',
 'keys':U+'90d25d1d-13758062_2160_3840_25fps.mp4','tl':U+'f281dfb5-15859797_1080_1920_30fps.mp4',
 'desk':U+'a2b1b673-12656380_1080_1920_30fps.mp4','car':U+'e4c79bf0-13643261_1080_1920_30fps.mp4',
 'flor':U+'26168e2d-6912182-uhd_2160_3840_24fps.mp4',
 'vsl':U+'8fb84f5f-7413801-hd_1080_1920_24fps.mp4','ring':U+'2ba2d960-6595460-uhd_2160_3840_30fps.mp4','studio':U+'3a10420b-14478811_1080_1920_30fps.mp4','pod':U+'6878736-uhd_2160_4096_25fps.mp4','glass':U+'7261920-uhd_2160_3840_25fps.mp4'}
FPS=25; BEAT=0.557; T0=2.2
def fr(t): return round(t*FPS)
GRADE="eq=contrast=1.13:saturation=1.25:brightness=0.005,colorbalance=rs=.03:gs=.005:bs=-.035,vignette=PI/5"
RAW="eq=contrast=.82:saturation=.3:brightness=-.04,gblur=sigma=.6"
def seg(name,clip,ss,nf,flt,zoom=0.07,speed=1.0,shake=False):
    d=nf/FPS
    z=f"scale=w='trunc(720*(1+{zoom}*t/{d:.3f})/2)*2':h=-2:eval=frame,crop=720:1280"
    if shake: z=f"scale=780:-2,crop=720:1280:x='30+14*sin(t*7.3)+6*sin(t*17)':y='(ih-1280)/2+12*sin(t*5.1)+5*sin(t*13)'"
    vf=f"setpts=PTS/{speed},fps={FPS},scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,{z},{flt},setsar=1"
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(ss),'-i',C[clip],'-vf',vf,'-frames:v',str(nf),'-an',
        '-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p',f'{name}.mp4'],check=True)
segs=[]
# 0: raw part
segs.append(('s00','glass',6.0,fr(T0),RAW,0,1.0,True))
mont=[('glass',8.0),('ring',3.0),('vsl',2.5),('pod',3.0),('coffee',2.0),('keys',5.0),('pod',24.0),('tl',2.0),('ring',6.5),('nails',6.0),('studio',6.0)]
b=[fr(T0+i*BEAT) for i in range(12)]
for i,(c,ss) in enumerate(mont):
    segs.append((f's{i+1:02d}',c,ss,b[i+1]-b[i],GRADE,0.08,1.0,False))
E1=fr(T0+11*BEAT); E2=fr(T0+15*BEAT); E3=fr(T0+19*BEAT)
segs.append(('s12','vsl',5.0,E2-E1,GRADE,0.05,0.8,False))
segs.append(('s13','desk',0.6,E3-E2,GRADE,0.06,1.0,False))
for s in segs: seg(*s)
import shutil
for n,f in [('s00',f"fade=out:st={fr(T0)/FPS-0.12:.3f}:d=0.12:color=white"),('s01','fade=in:st=0:d=0.14:color=white')]:
    subprocess.run(['ffmpeg','-v','error','-y','-i',n+'.mp4','-vf',f,'-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p','_t.mp4'],check=True); shutil.move('_t.mp4',n+'.mp4')
open('list.txt','w').write(''.join(f"file '{s[0]}.mp4'\n" for s in segs))
subprocess.run('ffmpeg -v error -y -f concat -i list.txt -c copy body.mp4',shell=True,check=True)
TOT=E3/FPS
# text timeline: (png, start, end, y)
tb=lambda k:(T0+k*BEAT)
TX=[('t1',0.15,T0,150),('t2',1.0,T0,330),
    ('w1',tb(0),tb(4),190),('w2',tb(4),tb(8),190),('w3',tb(8),tb(11),190),
    ('e1',tb(11),TOT,150),('e2',tb(13),TOT,300)]
inp=['-i','body.mp4','-loop','1','-framerate',str(FPS),'-t',f'{TOT:.3f}','-i','grad.png']; fc=['[0:v][1:v]overlay=0:0[g]']; last='[g]'
# flash
for i,(k,a,e,y) in enumerate(TX):
    inp+=['-loop','1','-framerate',str(FPS),'-t',f'{TOT:.3f}','-i',f'{k}.png']; i2=i+2
    fo=f",fade=out:st={e-0.1:.3f}:d=0.1:alpha=1" if e<TOT-0.01 else ''
    fc.append(f"[{i2}:v]format=rgba,fade=in:st={a:.3f}:d=0.12:alpha=1{fo}[i{i}]")
    fc.append(f"{last}[i{i}]overlay=x=0:y='{y}+36*max(0\\,1-(t-{a:.3f})/0.16)':enable='between(t,{a:.3f},{e:.3f})'[o{i}]"); last=f'[o{i}]'
MS=21.073-T0
inp+=['-ss',f'{MS:.3f}','-t',f'{TOT:.3f}','-i',U+'e955ad36-mixkit-upbeat-jazz-644.mp3']
fc.append(f"[{len(TX)+2}:a]afade=in:d=0.3,afade=out:st={TOT-0.6:.3f}:d=0.6[a]")
subprocess.run(['ffmpeg','-v','error','-y',*inp,'-filter_complex',';'.join(fc),'-map',last,'-map','[a]',
  '-c:v','libx264','-preset','slow','-crf','31','-pix_fmt','yuv420p','-movflags','+faststart',
  '-c:a','aac','-b:a','64k','-t',f'{TOT:.3f}','reel.mp4'],check=True)
print('TOT',TOT)
