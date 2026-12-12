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
TOP=[0,0,1]; UPY=[0,1,0]
V=[]
def view(step,vid,show,new,dv,size='main',cap='',**kw):
    V.append(dict(id='tower%02d%s'%(step,vid),step=step,size=size,caption=cap,show=show,new=new,view=dv,**kw))
def mv(paths,v): return {p:v for p in paths}
def cen(p):
    o=[x for x in inv if x['path']==p][0]; return [(a+b)/2 for a,b in zip(o['min'],o['max'])]
hubins=S('HWN-0011',lambda c:c[2]<60)
view(1,'a',hub,{'HWN-0011':hubins},TOP,up=UPY,cap='Top face')
view(1,'b',hub,{},ISO,size='small')
view(2,'a',ad1+ad1i,{'HWN-0011':ad1i},ISO)
view(2,'b',ad1+ad1i,{},TOP,up=UPY,size='small',cap='From above')
# 3: one nut and screw pulled apart, close-up
n1=sorted(S('HWN-0013',rail1),key=lambda p:cen(p)[2])[0]; s1=sorted(S('HWB-0032',rail1),key=lambda p:cen(p)[2])[0]
c1=cen(n1)
view(3,'a',r1+nuts1,{'HWN-0013':[n1],'HWB-0032':[s1],'HWX-0002':r1},[0.5,1,0.4],moves={n1:[0,18,0],s1:[0,-18,0]},target=[c1[0],c1[1]-3,c1[2]+12],extent=70,cap='Close-up of the lowest pair, pulled apart')
view(3,'b',r1+nuts1,{},[0.4,1,0.3],size='small',cap='All pairs on one rail')
# 4: adapter close-up with its screws pulled out
a1=[p for p in S('PST-0008') if abs(cen(p)[2]-159)<5]
sc=[p for p in S('HWB-0031') if abs(cen(p)[2]-159)<8]
m4={p:[cen(p)[0]*1.5,cen(p)[1]*1.5,0] for p in sc}
view(4,'a',extr,{'PST-0008':a1,'HWB-0031':sc,'HWX-0007':S('HWX-0007'),'HWN-0015':S('HWN-0014')[:2]},ISO,moves=m4,target=[0,0,159],extent=110,cap='Lowest adapter, screws pulled out')
view(4,'b',extr,{},ISO,size='small')
view(5,'a',hub+extr+brk,{'HWX-0008':S('HWX-0008'),'HWB-0032':S('HWB-0032',lambda c:not onrail(c))},ISO,target=[0,0,70],extent=140,cap='Close-up at the hub')
view(5,'b',hub+extr+brk,{},ISO,size='small')
sp=[p for p in S('HWS-0003') if cen(p)[1]>40 and abs(cen(p)[2]-159)<10]; bs=[p for p in S('HWB-0033') if cen(p)[1]>40 and abs(cen(p)[2]-159)<10]
view(6,'a',hub+extr+brk+rails,{'HWS-0003':sp,'HWB-0033':bs,'HWX-0002':r1},[0.6,1,0.5],moves={**mv(bs,[0,30,0]),**mv(sp,[0,14,0])},target=[0,60,159],extent=70,cap='Rail on the lowest adapter, spacer and screw pulled out')
view(6,'b',hub+extr+brk+rails,{},ISO,size='small')
t1=sorted(S('HWB-0028'),key=lambda p:cen(p)[2])[0]; tc=cen(t1)
trayp=[p for p in S('PST-0007') if cen(p)[1]>40 and cen(p)[2]<320]
view(7,'a',full,{'PST-0007':trayp,'HWB-0028':[t1]},[0.35,1,0.15],moves={t1:[0,22,0]},target=[tc[0],tc[1]+10,tc[2]],extent=60,cap='Close-up: one tray screw pulled out')
view(7,'b',full,{},ISO,size='small')
view(8,'a',full,{'HWX-0004':S('HWX-0004')},ISO,moves=mv(S('HWX-0004'),[0,0,30]),target=[0,0,650],extent=80,cap='Close-up at the top')
view(9,'a',full,{},ISO)
json.dump(V,open('spec2_tower.json','w'),indent=0)
print(len(V))
