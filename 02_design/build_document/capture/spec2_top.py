import json
inv=json.load(open('inv_top.json'))['occ']
P=lambda o:o['path']
base=[P(o) for o in inv if o['path'].startswith('PST-A-0002')]
tower=[P(o) for o in inv if o['path'].startswith('PST-A-0003')]
def S(pn,pool=None): return [P(o) for o in inv if o['pn']==pn and (pool is None or P(o) in pool)]
brg=S('HWM-0002')+S('HWM-0003')+S('HWM-0004')+S('HWM-0006')
lip=S('PST-0009')+S('HWB-0006')
base_nob=[p for p in base if p not in brg]
shell=S('PST-0004',base); hub=S('PST-0001',tower); tray=S('PST-0007',tower)[:1]
ISO=[1,-1,0.8]; ISOB=[1,-1,-0.8]
V=[]
def view(step,vid,show,new,dv,size='main',cap='',**kw):
    V.append(dict(id='top%02d%s'%(step,vid),step=step,size=size,caption=cap,show=show,new=new,view=dv,**kw))
def cen(p):
    o=[x for x in inv if x['path']==p][0]; return [(a+b)/2 for a,b in zip(o['min'],o['max'])]
view(1,'a',base+tower+lip,{'PST-A-0002':shell,'PST-A-0003':tray},ISO)
view(2,'a',base_nob,{'HWB-0029':S('HWB-0029')},ISOB,moves={p:[0,0,-25] for p in S('HWB-0029')})
lips=S('PST-0009'); scr=S('HWB-0006')
m4={'PST-A-0003 Tower:1':[0,0,90]}
for p in lips+scr:
    c=cen(p); m4[p]=[0,40 if c[1]>14 else -40,30 if p in scr else 0]
hubc=cen(hub[0])
view(4,'a',base+tower+lip,{'PST-A-0003':hub,'PST-0009':lips,'HWB-0006':scr},ISO,moves=m4,target=[hubc[0],hubc[1],hubc[2]+20],extent=260,cap='Tower lifted, lip ring halves pulled apart')
view(4,'b',base+tower+lip,{},ISO,size='small',cap='Fitted')
view(5,'a',base+tower+lip,{'PST-0009':lips[:1]},ISO,target=[hubc[0],hubc[1],hubc[2]-30],extent=180,cap='Close-up at the lip ring')
view(5,'b',base+tower+lip,{},ISO,size='small')
json.dump(V,open('spec2_top.json','w'),indent=0)
print(len(V))
