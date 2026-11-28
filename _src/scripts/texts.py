import pathlib
from playwright.sync_api import sync_playwright
F='/home/claude/nadav/fonts/fontsource-karantina-5.3.0/files/karantina-hebrew-700-normal.woff2'
T={ 't1':('הסרטונים שלך…','#fff',128),
    't2':('לא מוכרים?','#e8a33d',150),
    'w1':('עוצר גלילה','#fff',150),
    'w2':('בונה אמון','#fff',150),
    'w3':('מביא הודעות','#e8a33d',150),
    'e1':('מתסריט.','#fff',150),
    'e2':('עד ריל.','#e8a33d',150),
    'ar':('↓','#fff',120)}
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':720,'height':300})
    for k,(s,c,z) in T.items():
        fam='Kar'
        open('tx.html','w').write(f"""<html dir=rtl><style>@font-face{{font-family:Kar;font-weight:700;src:url(file://{F})}}
        html,body{{margin:0;background:transparent}}div{{width:720px;text-align:center;font:700 {z}px/1 {fam};color:{c};letter-spacing:-.01em;
        text-shadow:0 4px 24px rgba(0,0,0,.55),0 1px 3px rgba(0,0,0,.6);padding:30px 0}}</style><div id=d>{s}</div></html>""");pg.goto('file:///home/claude/nadav/reel/tx.html')
        pg.wait_for_timeout(300)
        pg.locator('#d').screenshot(path=f'{k}.png',omit_background=True)
    b.close()
