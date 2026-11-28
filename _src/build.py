import base64, re, pathlib
s=pathlib.Path('src.html').read_text()
b64=lambda f:base64.b64encode(pathlib.Path('media/'+f).read_bytes()).decode()
s=re.sub(r'\{\{FONT:(\w+)\}\}',lambda m:'data:font/woff2;base64,'+b64(m[1]+'.woff2'),s)
s=re.sub(r'\{\{IMG:(\w+)\}\}',lambda m:'data:image/jpeg;base64,'+b64(m[1]+'.jpg'),s)
s=s.replace('{{POSTER}}','data:image/jpeg;base64,'+b64('poster.jpg')).replace('{{VIDEO}}','data:video/mp4;base64,'+b64('reel.mp4'))
NP_WA=pathlib.Path('np_wa.txt').read_text().strip() if pathlib.Path('np_wa.txt').exists() else ''
s=s.replace('{{NP_WA}}',NP_WA)
assert '{{' not in s
pathlib.Path('index.html').write_text(s); print('index.html',round(len(s)/1024),'KB')
# גרסת תצוגה לטלפון: הכול בתוך קובץ אחד
VD={}
for f in sorted(pathlib.Path('v').iterdir()):
    mt='video/mp4' if f.suffix=='.mp4' else 'image/jpeg'
    VD[f.name]=f'data:{mt};base64,'+base64.b64encode(f.read_bytes()).decode()
for n,d in VD.items(): s=s.replace(f'"v/{n}"',f'"{d}"')
s=s.replace("wv.poster='v/w_'+k+'.jpg';wv.src='v/w_'+k+'.mp4';","wv.poster=VD['w_'+k+'.jpg'];wv.src=VD['w_'+k+'.mp4'];")
import json
s=s.replace('<script>','<script>const VD='+json.dumps(VD)+';',1)
pathlib.Path('preview.html').write_text(s); print('preview.html',round(len(s)/1024),'KB')
