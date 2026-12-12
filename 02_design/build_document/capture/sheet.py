import sys,json
from PIL import Image, ImageDraw
name=sys.argv[1]; r=json.load(open('res_%s.json'%name)); ids=sorted(r)
W=380; H=258; cols=4
sheet=Image.new('RGB',(W*cols,H*((len(ids)+cols-1)//cols)),'white')
for n,i in enumerate(ids):
    im=Image.open(r[i]['img']).convert('RGB'); d=ImageDraw.Draw(im)
    for k,pl in r[i]['pts'].items():
        for x,y in pl: x/=1.25;y/=1.25; d.ellipse([x-7,y-7,x+7,y+7],outline='red',width=4)
    im.thumbnail((W,H)); sheet.paste(im,((n%cols)*W,(n//cols)*H))
    ImageDraw.Draw(sheet).text(((n%cols)*W+5,(n//cols)*H+5),i,fill='blue')
sheet.save('sheet_%s.png'%name)
