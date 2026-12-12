import sys; sys.path.insert(0,'/workspace/work/sprites-blitz/_src')
from common import *
from PIL import ImageDraw
BG=(36,32,48,255)
items=[]
m=load_manifest()
P=['PLAYABLE-CLASSES.png','PETS-MOUNTS.png']+[s['file'] for s in m['sprites'] if s['category'] in ('monster','boss','items','tiles','fx')]
ims=[Image.open(os.path.join(OUT,f)).convert('RGBA') for f in P if os.path.exists(os.path.join(OUT,f))]
W=max(i.width for i in ims); H=sum(i.height+6 for i in ims)
c=Image.new('RGBA',(W,H),BG); y=0
for i in ims: c.alpha_composite(i,(0,y)); y+=i.height+6
preview(c, os.path.join(OUT,'CONTACT-SHEET.png'), 4 if W*4*H*4 < 200e6 else 2)
print(rezip())
