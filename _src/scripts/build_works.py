import subprocess, pathlib
from playwright.sync_api import sync_playwright
U='/mnt/user-data/uploads/'
C={'nails':U+'3997850-uhd_2160_4096_25fps.mp4','bakery':U+'d6e12e64-5930359-uhd_2160_3840_30fps.mp4',
 'coffee':U+'daba23d3-14364305-hd_1080_1920_25fps.mp4','gym':U+'e18b28bb-15079561_1080_1920_30fps.mp4',
 'chef':U+'4253335-uhd_2160_4096_25fps.mp4',
 'vsl':U+'8fb84f5f-7413801-hd_1080_1920_24fps.mp4','ring':U+'2ba2d960-6595460-uhd_2160_3840_30fps.mp4','pod':U+'6878736-uhd_2160_4096_25fps.mp4','glass':U+'7261920-uhd_2160_3840_25fps.mp4'}
MUS=U+'e955ad36-mixkit-upbeat-jazz-644.mp3'
FPS=25;BEAT=0.557;SEG=4*BEAT
G="eq=contrast=1.13:saturation=1.25:brightness=0.005,colorbalance=rs=.03:gs=.005:bs=-.035,vignette=PI/5"
W={'vsl':([('vsl',0.3),('vsl',2.6),('vsl',4.9),('vsl',7.0)],'איך הגעתי ל-40 מתאמנים','בלי פרסום ממומן',25),
   'talk':([('ring',0.2),('ring',2.4),('ring',4.5),('ring',6.6)],'3 טעויות','בסרטון הראשון שלך',40),
   'pod':([('pod',2.0),('pod',24.0),('pod',8.0),('pod',27.0)],'הקטע שכולם שיתפו','מהפרק השבוע',55),
   'cafe':([('coffee',0.4),('bakery',3.3),('coffee',5.6),('bakery',8.0)],'קפה ומאפה','רק בבוקר',70)}
F='/home/claude/nadav/fonts/fontsource-karantina-5.3.0/files/karantina-hebrew-700-normal.woff2';FL=F.replace('hebrew','latin')
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':480,'height':300})
    for k,(_,a,c,_) in W.items():
        pathlib.Path('t.html').write_text(f"""<html dir=rtl><style>@font-face{{font-family:K;font-weight:700;src:url(file://{F})}}@font-face{{font-family:K;font-weight:700;src:url(file://{FL});unicode-range:U+0000-00FF}}html,body{{margin:0;background:transparent}}
        div{{width:480px;text-align:center;font:700 76px/.95 K;color:#fff;text-shadow:0 4px 22px rgba(0,0,0,.6);padding:24px 0}}span{{color:#e8a33d;display:block}}</style><div id=d>{a}<span>{c}</span></div></html>""")
        pg.goto('file://'+str(pathlib.Path('t.html').resolve()));pg.wait_for_timeout(250);pg.locator('#d').screenshot(path=f'{k}_t.png',omit_background=True)
    b.close()
import numpy as np
from PIL import Image
a=np.zeros((854,480,4),np.uint8)
for y in range(380):a[y,:,3]=int(140*(1-y/380)**1.6)
Image.fromarray(a).save('grad.png')
nf=round(SEG*FPS)
for k,(cuts,_,_,mo) in W.items():
    parts=[]
    for i,(c,ss) in enumerate(cuts):
        z=0.07 if i%2==0 else -0.0
        zf=f"scale=w='trunc(480*(1.08-0.08*t/{SEG:.3f})/2)*2':h=-2:eval=frame,crop=480:854" if i%2 else f"scale=w='trunc(480*(1+0.08*t/{SEG:.3f})/2)*2':h=-2:eval=frame,crop=480:854"
        vf=f"fps={FPS},scale=480:854:force_original_aspect_ratio=increase,crop=480:854,{zf},{G},setsar=1"
        o=f'{k}{i}.mp4';parts.append(o)
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(ss),'-i',C[c],'-vf',vf,'-frames:v',str(nf),'-an','-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p',o],check=True)
    pathlib.Path('l.txt').write_text(''.join(f"file '{x}'\n" for x in parts))
    subprocess.run('ffmpeg -v error -y -f concat -i l.txt -c copy body.mp4',shell=True,check=True)
    T=4*SEG; ms=0.464+round((mo-0.464)/BEAT)*BEAT
    fc=f"[0:v][1:v]overlay=0:0[g];[2:v]format=rgba,fade=in:st=0.15:d=0.15:alpha=1[t];[g][t]overlay=x=0:y='{(560 if k=="vsl" else 70)}+30*max(0\\,1-(t-0.15)/0.18)':enable='gte(t,0.15)'[v];[3:a]afade=in:d=0.2,afade=out:st={T-0.5:.3f}:d=0.5[a]"
    subprocess.run(['ffmpeg','-v','error','-y','-i','body.mp4','-loop','1','-framerate',str(FPS),'-t',f'{T:.3f}','-i','grad.png','-loop','1','-framerate',str(FPS),'-t',f'{T:.3f}','-i',f'{k}_t.png',
      '-ss',f'{ms:.3f}','-t',f'{T:.3f}','-i',MUS,'-filter_complex',fc,'-map','[v]','-map','[a]','-c:v','libx264','-preset','slow','-crf','32','-pix_fmt','yuv420p','-movflags','+faststart','-c:a','aac','-b:a','48k','-t',f'{T:.3f}',f'w_{k}.mp4'],check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-ss','1.4','-i',f'w_{k}.mp4','-frames:v','1','-q:v','7',f'w_{k}.jpg'],check=True)
