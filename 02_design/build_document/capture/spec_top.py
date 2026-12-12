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
st=[]
def add(i,show,new,view=ISO): st.append({'id':'top%02d'%i,'show':show,'new':new,'view':view})
add(1,base+tower+lip,{'PST-A-0002':shell,'PST-A-0003':tray})
add(2,base_nob,{'HWB-0029':S('HWB-0029')},ISOB)
add(3,base,{'HWM-0006':S('HWM-0006'),'HWM-0004':S('HWM-0004'),'HWM-0003':S('HWM-0003'),'HWM-0002':S('HWM-0002')})
add(4,base+tower+lip,{'PST-A-0003':hub,'PST-0009':S('PST-0009'),'HWB-0006':S('HWB-0006')})
add(5,base+tower+lip,{'PST-0009':S('PST-0009')[:1]})
json.dump(st,open('spec_top.json','w'),indent=0)
for s in st: print(s['id'],len(s['show']),{k:len(v) for k,v in s['new'].items()})
