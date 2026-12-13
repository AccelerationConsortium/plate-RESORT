import adsk.core, adsk.fusion, json, os, math
SP='C:/path/to/capture/work/'
def leaves(root):
    out={}
    def walk(occs,depth):
        for o in occs:
            if (o.isReferencedComponent and 'PST-A-' not in o.name) or depth>5: out[o.fullPathName]=o
            else: walk(o.childOccurrences,depth+1)
    walk(root.occurrences,0)
    return out
def find(root,occ,p):
    if p in occ: return occ[p]
    for o in root.allOccurrences:
        if o.fullPathName==p: return o
    raise KeyError(p)
def shift(o,v,sign):
    t=o.transform2; tr=t.translation
    tr.x+=sign*v[0]/10; tr.y+=sign*v[1]/10; tr.z+=sign*v[2]/10
    t.translation=tr; o.transform2=t
def views(name, ids):
    app=adsk.core.Application.get(); d=adsk.fusion.Design.cast(app.activeProduct)
    spec=json.load(open(SP+'spec2_'+name+'.json'))
    resf=SP+'res2_'+name+'.json'
    res=json.load(open(resf)) if os.path.exists(resf) else {}
    root=d.rootComponent; occ=leaves(root); vp=app.activeViewport
    for st in spec:
        if st['id'] not in ids: continue
        moved=[(find(root,occ,p),v) for p,v in st.get('moves',{}).items()]
        for o,v in moved: shift(o,v,1)
        show=set(st['show'])
        for p,o in occ.items():
            want=p in show
            if o.isLightBulbOn!=want: o.isLightBulbOn=want
        if st.get('target'):
            c=[x/10 for x in st['target']]
        else:
            mn=[1e9]*3; mx=[-1e9]*3
            for p in show:
                bb=occ[p].boundingBox
                for i,(a,b) in enumerate(((bb.minPoint.x,bb.maxPoint.x),(bb.minPoint.y,bb.maxPoint.y),(bb.minPoint.z,bb.maxPoint.z))):
                    if b-a>1e-6: mn[i]=min(mn[i],a); mx[i]=max(mx[i],b)
            c=[(mn[i]+mx[i])/2 for i in range(3)]
        dv=st['view']; up=st.get('up',[0,0,1])
        cam=vp.camera
        cam.cameraType=adsk.core.CameraTypes.OrthographicCameraType
        cam.target=adsk.core.Point3D.create(*c)
        cam.eye=adsk.core.Point3D.create(c[0]+dv[0]*100,c[1]+dv[1]*100,c[2]+dv[2]*100)
        cam.upVector=adsk.core.Vector3D.create(*up)
        cam.isSmoothTransition=False
        if st.get('extent'):
            vp.camera=cam
            e=cam.viewExtents
            for _ in range(4):
                cam=vp.camera
                a=vp.modelToViewSpace(adsk.core.Point3D.create(*c))
                b=vp.modelToViewSpace(adsk.core.Point3D.create(c[0]+up[0],c[1]+up[1],c[2]+up[2]))
                ppmm=math.hypot(b.x-a.x,b.y-a.y)/10
                vis=vp.height/ppmm
                cam.viewExtents=cam.viewExtents*(st['extent']/vis)
                cam.isSmoothTransition=False
                vp.camera=cam; vp.refresh()
        else:
            vp.camera=cam; vp.fit()
        vp.refresh()
        vp.saveAsImageFile(SP+st['id']+'.png',vp.width,vp.height)
        pts={}
        for key,paths in st['new'].items():
            pl=[]
            for p in paths:
                bb=find(root,occ,p).boundingBox
                x=bb.maxPoint.x if st.get('rim') else (bb.minPoint.x+bb.maxPoint.x)/2
                v=vp.modelToViewSpace(adsk.core.Point3D.create(x,(bb.minPoint.y+bb.maxPoint.y)/2,(bb.minPoint.z+bb.maxPoint.z)/2))
                pl.append([v.x,v.y])
            pts[key]=pl
        trails=[]
        mv=st.get('moves',{})
        for key,paths in st['new'].items():
            for p in paths:
                if p not in mv: continue
                bb=find(root,occ,p).boundingBox
                c3=[(bb.minPoint.x+bb.maxPoint.x)/2,(bb.minPoint.y+bb.maxPoint.y)/2,(bb.minPoint.z+bb.maxPoint.z)/2]
                a=vp.modelToViewSpace(adsk.core.Point3D.create(*c3))
                v=mv[p]
                b=vp.modelToViewSpace(adsk.core.Point3D.create(c3[0]-v[0]/10,c3[1]-v[1]/10,c3[2]-v[2]/10))
                trails.append([a.x,a.y,b.x,b.y])
        res[st['id']]={'img':st['id']+'.png','pts':pts,'trails':trails}
        json.dump(res,open(resf,'w'),indent=0)
        for o,v in moved: shift(o,v,-1)
def thumbs(items, view=(1,-1,0.8)):
    app=adsk.core.Application.get(); d=adsk.fusion.Design.cast(app.activeProduct)
    occ=leaves(d.rootComponent); vp=app.activeViewport
    sf=SP+'th_scale.json'; sc=json.load(open(sf)) if os.path.exists(sf) else {}
    for o in occ.values():
        if o.isLightBulbOn: o.isLightBulbOn=False
    n=math.sqrt(view[0]**2+view[1]**2)
    h=(-view[1]/n, view[0]/n, 0)  # horizontal screen direction
    for pn,p in items:
        o=occ[p]; o.isLightBulbOn=True
        bb=o.boundingBox
        c=[(bb.minPoint.x+bb.maxPoint.x)/2,(bb.minPoint.y+bb.maxPoint.y)/2,(bb.minPoint.z+bb.maxPoint.z)/2]
        cam=vp.camera
        cam.cameraType=adsk.core.CameraTypes.OrthographicCameraType
        cam.target=adsk.core.Point3D.create(*c)
        cam.eye=adsk.core.Point3D.create(c[0]+view[0]*100,c[1]+view[1]*100,c[2]+view[2]*100)
        cam.upVector=adsk.core.Vector3D.create(0,0,1); cam.isSmoothTransition=False
        vp.camera=cam; vp.fit(); vp.refresh()
        vp.saveAsImageFile(SP+'th_'+pn+'.png',vp.width,vp.height)
        a=vp.modelToViewSpace(adsk.core.Point3D.create(*c))
        b=vp.modelToViewSpace(adsk.core.Point3D.create(c[0]+h[0],c[1]+h[1],c[2]))
        sc[pn]=math.hypot(b.x-a.x,b.y-a.y)/10/1.25   # image px per mm
        o.isLightBulbOn=False
    json.dump(sc,open(sf,'w'))
