from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
for name,font in [('body','Serif'),('sans','Sans'),('bold','Sans-Bold')]:
    pm.registerFont(TTFont(name,'/usr/share/fonts/truetype/dejavu/DejaVu'+font+'.ttf'))
pdf=Canvas('Four-Sample-Recovery-v2.pdf',pagesize=(612,792))
pdf.setTitle('Four samples of a repeated exponential | Exact ambiguity thresholds')
pdf.setAuthor('Adaptive Pi Space research draft')
def line(x,y,s,f='sans',size=9,col='#11675f'):
    assert pm.stringWidth(s,f,size)<560-x+1,s
    miss=[i for i in s if ord(i) not in pm.getFont(f).face.charWidths]
    if miss:print('missing',miss)
    pdf.setFillColor(col);pdf.setFont(f,size);pdf.drawString(x,y,s)
for n,page in enumerate(open('manuscript.txt').read().split('\n@\n'),1):
    line(52,750,'ADAPTIVE PI SPACE     /     RECOVERY THEORY','bold')
    line(426,750,'REVIEW DRAFT     •     02','bold',8)
    pdf.setStrokeColor('#accac6');pdf.line(52,738,560,738)
    y=705
    for p in page.splitlines():
        if p.startswith('#'):line(52,y,p[1:],'bold',20,'#102e43');y-=24
        elif p.startswith('+'):line(52,y,p[1:],'sans',12);y-=18
        elif p.startswith('!'):y-=5;line(52,y,p[1:],'bold',12);y-=18
        elif p.startswith('='):
            pdf.setFillColor('#edf6f4');pdf.rect(52,y-6,508,22,fill=1,stroke=0)
            line(64,y,p[1:],'sans',11);y-=24
        else:
            size=10.3 if n==5 else 11.3
            for s in simpleSplit(p,'body',size,506):
                line(52,y,s,'body',size,'#172e3c');y-=size*1.45
            y-=7
    print(n,y)
    line(52,31,'December 2026     /     Not peer reviewed','sans',8)
    line(518,31,f'{n}   /   6','bold',9)
    pdf.showPage()
pdf.save()
