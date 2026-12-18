"""Simple to-scale schematic drawings (mm units) for parts with no CAD model. Approximate sizes."""
G='#9a9a9a'; D='#555'
def svg(w,h,body): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}mm" height="{h}mm">{body}</svg>'
def R(x,y,w,h,f=G,rx=0.3,s=D,sw=0.25): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{f}" stroke="{s}" stroke-width="{sw}"/>'
def C(x,y,r,f=G,s=D,sw=0.25): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" stroke="{s}" stroke-width="{sw}"/>'
def L(x1,y1,x2,y2,c='#333',w=0.6): return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>'
def ferrule(col,cd,sd,sl): return svg(6+sl+1,cd+1,R(0.5,0.5,6,cd,col)+R(6.5,0.5+(cd-sd)/2,sl,sd,'#c9c9c9'))
def receptacle(L_,W,col): return svg(L_+1,W+1,R(0.5,0.5,L_*0.45,W,col,1)+R(0.5+L_*0.45,0.5+W*0.15,L_*0.55,W*0.7,'#d8d8d8',0.5))
def cable(L_,end,col='#222',lab=''):
    e={'rj45':(12,8),'usb':(10,7),'jst':(5,4),'dupont':(14,2.6)}[end]
    w=L_; h=e[1]+1
    return svg(w+1,h,R(0.5,0.5,e[0],e[1],'#bbb')+L(e[0],h/2,w-e[0],h/2,col,1.2)+R(w-e[0]+0.5,0.5,e[0],e[1],'#bbb'))
S={}
S['ECJ-0001']=ferrule('#f4f4f4',3.0,1.4,8)
S['ECJ-0002']=ferrule('#f2d43a',2.4,1.1,6)
S['ECJ-0003']=receptacle(18,4.5,'#e8e2c8')
S['ECJ-0017']=receptacle(22,7,'#e8e2c8')
S['ECJ-0025']=svg(18,6,R(0.3,0.9,9,4.2,'#d33',1)+f'<path d="M9.3 1.8 h3 a2.75 2.75 0 1 1 0 2.4 h-3 z" fill="#c9c9c9" stroke="{D}" stroke-width="0.25"/><circle cx="14.6" cy="3" r="1.5" fill="#fff" stroke="{D}" stroke-width="0.25"/>')
S['ECJ-0009']=svg(22,7,R(0.5,1.25,10,4.5,'#d33',1)+f'<path d="M10.5 0.5 h11 v2.2 h-6 v1.6 h6 v2.2 h-11 z" fill="#c9c9c9" stroke="{D}" stroke-width="0.25"/>')
S['ECJ-0013']=svg(28,14,R(0.5,0.5,27,13,'#e9e9e9',1.5)+R(3,0.5,7,4,'#f39200',0.6)+R(18,0.5,7,4,'#f39200',0.6))
S['ECJ-0007']=svg(51,21,R(0.5,0.5,14,20,'#555',2)+R(14.5,3,36,15,'#333',2))
S['ECS-0001']=svg(52,10,R(0.5,0.5,21,9,'#888',2)+L(21.5,3.5,51,3.5,'#111',0.5)+L(21.5,6.5,51,6.5,'#111',0.5))
S['ECX-0001']=svg(16,12,f'<path d="M0.5 0.5 h11 l3 3 v8 h-14 z" fill="#333" stroke="{D}" stroke-width="0.25"/>')
S['ECM-0007']=svg(66,31.5,R(0.5,0.5,65,30.5,'#c0272d',2)+R(7,2,51,5,'#222',0.3)+''.join(C(3.5+x*58,3.5+y*24.5,1.4,'#fff') for x in (0,1) for y in (0,1)))
S['ECF-0001']=svg(57,41,R(0.5,0.5,56,40,'#666',2)+C(36,20.5,13,'#222'))
S['ECP-0004']=svg(76,46,R(0.5,0.5,75,45,'#222',3)+R(20,40,35,5,'#444'))
S['ECW-0001']=cable(100,'jst')
S['ECW-0003']=cable(150,'rj45')
S['ECW-0004']=cable(150,'usb')
S['ECW-0005']=cable(150,'dupont','#e33')
S['HWA-0001']=svg(24,71,R(0.5,15,23,55,'#2d6cb5',3)+R(7,0.5,10,15,'#e33',1))
S['HWA-0002']=svg(31,86,R(0.5,20,30,65,'#2d6cb5',4)+R(10,0.5,11,20,'#ddd',1))
S['HWT-0001']=svg(88,88,C(44,44,43,'#c8811a')+C(44,44,38,'#fff'))
S['HWX-0009']=svg(101,4,R(0.5,0.5,92,2.5,'#222',1)+R(92,0,8,4,'#222',0.5))
S['HWB-0037']=svg(11,6,R(0.5,0.5,1.75,5,'#bbb',0.6)+R(2.25,1.75,8,2.5,'#ccc',0.1))
S['HWN-0015']=svg(16,12,R(0.5,0.5,15,11,'#999',1)+C(8,6,3,'#fff'))
