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
def c(o): return o
st=[]
def add(i,show,new,view): st.append({'id':'base%02d'%i,'show':show,'new':new,'view':view})
add(1,carrier,{'PST-0002':S('PST-0002'),'HWN-0009':S('HWN-0009',*R(1,5))},ISOB)
add(2,shell,{'PST-0004':S('PST-0004'),'HWN-0009':S('HWN-0009',*R(5,9)),'HWN-0008':S('HWN-0008',*R(1,5))},ISO)
add(3,deck,{'PST-0003':S('PST-0003'),'HWN-0008':S('HWN-0008',*R(6,14))},ISO)
add(4,floor,{'PST-0005':S('PST-0005'),'HWN-0007':S('HWN-0007',*R(1,5)),'HWN-0008':S('HWN-0008',14,15),'HWN-0009':S('HWN-0009',9,10,11)},ISO)
add(5,emount,{'PST-0006':S('PST-0006'),'HWN-0007':S('HWN-0007',*R(5,9))},ISO)
add(6,motor,{'ECA-0001':S('ECA-0001'),'HWX-0005':S('HWX-0005')},ISOB)
add(7,motorasm,{'PST-0006':S('PST-0006'),'HWB-0009':S('HWB-0009',1,2),'ECM-0005':S('ECM-0005'),'HWB-0037':S('HWB-0003',*R(5,9))},ISOB)
add(8,motorasm,{'ECS-0001':S('ECA-0001')},ISO)
add(9,carrierasm,{'HWB-0017':S('HWB-0017',*R(1,5)),'HWM-0001':S('HWM-0001')},ISO)
add(10,deckasm,{'PST-0003':S('PST-0003'),'HWB-0017':S('HWB-0017',*R(5,9))},ISOB)
add(11,deckasm2,{'PST-0010':S('PST-0010'),'ECX-0002':S('ECX-0002'),'HWB-0002':S('HWB-0002',1,2),'HWN-0001':S('HWN-0001',1,2),'HWB-0007':S('HWB-0007',3,4)},ISO)
add(12,floor+fl12,{'ECP-0002':S('ECP-0002'),'HWB-0007':S('HWB-0007',1,2),'ECM-0008':S('ECM-0008'),'HWB-0001':S('HWB-0001',1,2)},ISO)
add(13,floor+fl12+fl13,{'ECM-0006':S('ECM-0006'),'HWB-0003':S('HWB-0003',*R(1,5))},ISO)
add(14,floor+fl12+fl13+fl14,{'ECM-0001':S('ECM-0001'),'HWB-0011':S('HWB-0011',1,2)},ISO)
add(15,floorasm,{'HWS-0005':S('HWS-0005'),'HWS-0002':S('HWS-0002')},ISO)
add(16,shellasm,{'ECX-0003':S('ECX-0003'),'ECJ-0004':S('ECJ-0004'),'ECJ-0005':S('ECJ-0005'),'ECJ-0006':S('ECJ-0006')},PANEL)
add(17,base,{'PST-0004':S('PST-0004'),'HWB-0017':S('HWB-0017',*R(13,17))},ISOB)
add(18,base,{'ECW-0003':S('ECJ-0005'),'ECW-0004':S('ECM-0008'),'ECP-0004':S('ECJ-0004')},ISO)
add(19,full,{'PST-0003':S('PST-0003'),'HWB-0007':S('HWB-0007',*R(6,10)),'HWB-0018':S('HWB-0018'),'ECW-0001':S('ECM-0005')+S('ECM-0001')},ISO)
add(20,full,{'ECJ-0007':S('ECJ-0006')},PANEL)
add(21,full,{},PANEL)
json.dump(st,open('spec_base.json','w'),indent=0)
print(len(st),'steps')
