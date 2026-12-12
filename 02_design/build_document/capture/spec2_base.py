import json,re
inv=json.load(open('inv_base.json'))
occ=inv['occ']
def key(o):
    m=re.search(r':(\d+)$',o['path']); return o['pn'],int(m.group(1))
idx={key(o):o['path'] for o in occ}
def S(pn,*nums):
    if not nums: return [p for (q,n),p in idx.items() if q==pn]
    return [idx[(pn,n)] for n in nums]
R=range
ISO=[1,-1,0.8]; ISOB=[1,-1,-0.8]; PANEL=[0.7,1,0.5]
carrier=S('PST-0002')+S('HWN-0009',*R(1,5))
shell=S('PST-0004')+S('HWN-0009',*R(5,9))+S('HWN-0008',*R(1,5))
deck=S('PST-0003')+S('HWN-0008',*R(6,14))
floor=S('PST-0005')+S('HWN-0007',*R(1,5))+S('HWN-0008',14,15)+S('HWN-0009',9,10,11)
emount=S('PST-0006')+S('HWN-0007',*R(5,9))
motor=S('ECA-0001')+S('HWX-0005')
enc=emount+S('HWB-0009',1,2)+S('ECM-0005')+S('HWB-0003',*R(5,9))
motorasm=motor+enc
carrierasm=carrier+motorasm+S('HWB-0017',*R(1,5))+S('HWM-0001')
deckasm=deck+carrierasm+S('HWB-0017',*R(5,9))
limit=S('PST-0010')+S('ECX-0002')+S('HWB-0002',1,2)+S('HWN-0001',1,2)+S('HWB-0007',3,4)
deckasm2=deckasm+limit
fl12=S('ECP-0002')+S('HWB-0007',1,2)+S('ECM-0008')+S('HWB-0001',1,2)
fl13=S('ECM-0006')+S('HWB-0003',*R(1,5))
fl14=S('ECM-0001')+S('HWB-0011',1,2)
fl15=S('HWS-0005')+S('HWS-0002')
panel=S('ECX-0003')+S('ECJ-0004')+S('ECJ-0005')+S('ECJ-0006')
floorasm=floor+fl12+fl13+fl14+fl15
shellasm=shell+panel
base=floorasm+shellasm+S('HWB-0017',*R(13,17))
full=base+deckasm2+S('HWB-0007',*R(6,10))+S('HWB-0018')
TOP=[0,0,1]; BOT=[0,0,-1]; UPY=[0,1,0]
V=[]
def view(step,vid,show,new,dv,size='main',cap='',**kw):
    V.append(dict(id='base%02d%s'%(step,vid),step=step,size=size,caption=cap,show=show,new=new,view=dv,**kw))
def mv(paths,v): return {p:v for p in paths}
def cen(path):
    o=[x for x in occ if x['path']==path][0]; return [(a+b)/2 for a,b in zip(o['min'],o['max'])]
# 1-5 inserts: flat view of the face, small iso to identify the part
view(1,'a',carrier,{'HWN-0009':S('HWN-0009',*R(1,5))},BOT,up=UPY,cap='Underside')
view(1,'b',carrier,{},ISOB,size='small')
view(2,'a',shell,{'HWN-0008':S('HWN-0008',*R(1,5))},TOP,up=UPY,cap='Top rim')
view(2,'b',shell,{'HWN-0009':S('HWN-0009',*R(5,9))},BOT,up=UPY,cap='Bottom flange')
view(2,'c',shell,{},ISO,size='small')
view(3,'a',deck,{'HWN-0008':S('HWN-0008',*R(6,14))},TOP,up=UPY,cap='Top face')
view(3,'b',deck,{},ISO,size='small')
view(4,'a',floor,{'HWN-0007':S('HWN-0007',*R(1,5)),'HWN-0008':S('HWN-0008',14,15),'HWN-0009':S('HWN-0009',9,10,11)},TOP,up=UPY,cap='Top face')
view(4,'b',floor,{},ISO,size='small')
view(5,'a',emount,{'HWN-0007':S('HWN-0007',*R(5,9))},TOP,up=UPY,cap='Top face')
view(5,'b',emount,{},ISO,size='small')
# 6 magnet: exploded close-up
mc=cen(S('HWX-0005')[0])
view(6,'a',motor,{'HWX-0005':S('HWX-0005'),'ECA-0001':S('ECA-0001')},ISOB,moves=mv(S('HWX-0005'),[0,0,-25]),target=[mc[0],mc[1],mc[2]-10],extent=60,cap='Rear shaft end, magnet shown pulled off')
view(6,'b',motor,{},ISOB,size='small')
# 7 encoder: exploded
m7={}
m7.update(mv(emount,[0,0,-25])); m7.update(mv(S('HWB-0009',1,2),[0,0,-48])); m7.update(mv(S('ECM-0005'),[0,0,-70])); m7.update(mv(S('HWB-0003',*R(5,9)),[0,0,-90]))
view(7,'a',motorasm,{'PST-0006':S('PST-0006'),'HWB-0009':S('HWB-0009',1,2),'ECM-0005':S('ECM-0005'),'HWB-0037':S('HWB-0003',*R(5,9))},ISOB,moves=m7,target=[mc[0],mc[1],mc[2]-40],extent=120,cap='Exploded: mount, M3 screws, board, M2.5 screws')
view(7,'b',motorasm,{},ISOB,size='small',cap='Fitted')
view(8,'a',motorasm,{'ECS-0001':S('ECA-0001')},ISO)
# 9 motor and coupling on carrier
m9=mv(motorasm,[0,0,-45]); m9.update(mv(S('HWM-0001'),[0,0,35]))
view(9,'a',carrierasm,{'HWB-0017':S('HWB-0017',*R(1,5)),'HWM-0001':S('HWM-0001'),'ECA-0001':S('ECA-0001')},ISO,moves=m9,cap='Exploded')
view(9,'b',carrierasm,{},ISO,size='small',cap='Fitted')
# 10 carrier on deck, from below
view(10,'a',deckasm,{'PST-0003':S('PST-0003'),'HWB-0017':S('HWB-0017',*R(5,9))},ISOB,moves=mv(S('HWB-0017',*R(5,9)),[0,0,-30]))
# 11 limit switch close-up exploded
lc=cen(S('ECX-0002')[0])
m11=mv(S('HWB-0002',1,2),[0,22,0]); m11.update(mv(S('ECX-0002'),[0,10,0])); m11.update(mv(S('HWN-0001',1,2),[0,-12,0])); m11.update(mv(S('HWB-0007',3,4),[0,0,-25]))
view(11,'a',deckasm2,{'PST-0010':S('PST-0010'),'ECX-0002':S('ECX-0002'),'HWB-0002':S('HWB-0002',1,2),'HWN-0001':S('HWN-0001',1,2),'HWB-0007':S('HWB-0007',3,4)},[0.7,1,0.6],moves=m11,target=[lc[0],lc[1]+5,lc[2]-5],extent=85,cap='Close-up, exploded')
view(11,'b',deckasm2,{},ISO,size='small',cap='Where it goes')
view(12,'a',floor+fl12,{'ECP-0002':S('ECP-0002'),'HWB-0007':S('HWB-0007',1,2),'ECM-0008':S('ECM-0008'),'HWB-0001':S('HWB-0001',1,2)},ISO)
view(13,'a',floor+fl12+fl13,{'ECM-0006':S('ECM-0006'),'HWB-0003':S('HWB-0003',*R(1,5))},ISO,moves=mv(S('HWB-0003',*R(1,5)),[0,0,15]))
view(14,'a',floor+fl12+fl13+fl14,{'ECM-0001':S('ECM-0001'),'HWB-0011':S('HWB-0011',1,2)},ISO,moves=mv(S('HWB-0011',1,2),[0,0,12]))
view(15,'a',floorasm,{'HWS-0005':S('HWS-0005'),'HWS-0002':S('HWS-0002')},ISO,moves=mv(S('HWS-0002'),[0,0,25]),cap='Upper standoffs shown lifted')
# 16 panel: close-up from outside, parts pulled out
pc=cen(S('ECJ-0005')[0])
view(16,'a',shellasm,{'ECX-0003':S('ECX-0003'),'ECJ-0004':S('ECJ-0004'),'ECJ-0005':S('ECJ-0005'),'ECJ-0006':S('ECJ-0006')},[0.25,1,0.25],moves=mv(panel,[0,30,0]),target=[-14,pc[1]+10,pc[2]],extent=90,cap='Panel, from outside; parts shown pulled out')
view(16,'b',shellasm,{},PANEL,size='small')
view(17,'a',base,{'PST-0004':S('PST-0004'),'HWB-0017':S('HWB-0017',*R(13,17))},ISOB,moves=mv(S('HWB-0017',*R(13,17)),[0,0,-25]))
view(18,'a',base,{'ECW-0003':S('ECJ-0005'),'ECW-0004':S('ECM-0008'),'ECP-0004':S('ECJ-0004')},ISO)
m19=mv(deckasm2,[0,0,60]); m19.update(mv(S('HWB-0007',*R(6,10))+S('HWB-0018'),[0,0,95]))
view(19,'a',full,{'PST-0003':S('PST-0003'),'HWB-0007':S('HWB-0007',*R(6,10)),'HWB-0018':S('HWB-0018'),'ECW-0001':S('ECM-0005')+S('ECM-0001')},ISO,moves=m19,cap='Deck shown lifted')
view(19,'b',full,{},ISO,size='small',cap='Fitted')
jc=cen(S('ECJ-0006')[0])
view(20,'a',full,{'ECJ-0007':S('ECJ-0006')},[0.25,1,0.25],target=jc,extent=50,cap='E-stop socket')
view(20,'b',full,{},PANEL,size='small')
view(21,'a',full,{},PANEL)
json.dump(V,open('spec2_base.json','w'),indent=0)
print(len(V),'views')
