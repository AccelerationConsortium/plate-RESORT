import json
inv=json.load(open('inv_tower.json'))['occ']
def C(o): return [(a+b)/2 for a,b in zip(o['min'],o['max'])]
def S(pn,f=lambda c:True): return [o['path'] for o in inv if o['pn']==pn and f(C(o))]
ISO=[1,-1,0.8]
hub=S('PST-0001')+S('HWN-0011',lambda c:c[2]<60)
ad1=[o['path'] for o in inv if o['pn']=='PST-0008' and abs(C(o)[2]-159)<5]
ad1i=S('HWN-0011',lambda c:abs(c[2]-159)<8)
adapters=S('PST-0008')+S('HWN-0011',lambda c:c[2]>=60)
onrail=lambda c:abs(abs(c[0])-60)<20 and abs(c[1])<10 or abs(abs(c[1])-60)<20 and abs(c[0])<10
rail1=lambda c:c[1]>40 and abs(c[0])<10
r1=[o['path'] for o in inv if o['pn']=='HWX-0002' and C(o)[1]>40]
nuts1=S('HWN-0013',rail1)+S('HWB-0032',rail1)
extr=S('HWX-0007')+S('HWN-0014')+adapters+S('HWB-0031')
brk=S('HWX-0008')+S('HWB-0032',lambda c:not onrail(c))
rails=S('HWX-0002')+S('HWN-0013')+S('HWB-0032',onrail)+S('HWS-0003')+S('HWB-0033')
trays=S('PST-0007')+S('HWB-0028')
full=hub+extr+brk+rails+trays+S('HWX-0004')
st=[]
def add(i,show,new,view=ISO): st.append({'id':'tower%02d'%i,'show':show,'new':new,'view':view})
add(1,hub,{'PST-0001':S('PST-0001'),'HWN-0011':S('HWN-0011',lambda c:c[2]<60)})
add(2,ad1+ad1i,{'PST-0008':ad1,'HWN-0011':ad1i})
add(3,r1+nuts1,{'HWX-0002':r1,'HWN-0013':S('HWN-0013',rail1)[:5],'HWB-0032':S('HWB-0032',rail1)[:5]},[0.4,1,0.3])
add(4,extr,{'HWX-0007':S('HWX-0007'),'HWN-0015':S('HWN-0014')[:4],'PST-0008':S('PST-0008'),'HWB-0031':S('HWB-0031')[:4]})
add(5,hub+extr+brk,{'HWX-0008':S('HWX-0008'),'HWB-0032':S('HWB-0032',lambda c:not onrail(c))})
add(6,hub+extr+brk+rails,{'HWX-0002':S('HWX-0002'),'HWS-0003':S('HWS-0003')[:4],'HWB-0033':S('HWB-0033')[:4]})
add(7,full,{'PST-0007':S('PST-0007'),'HWB-0028':S('HWB-0028')[:6]})
add(8,full,{'HWX-0004':S('HWX-0004')})
add(9,full,{})
for s in st: print(s['id'],len(s['show']),{k:len(v) for k,v in s['new'].items()})
json.dump(st,open('spec_tower.json','w'),indent=0)
