import adsk.core, adsk.fusion, json, re, os
SP='C:/path/to/capture/work/'
def leaves(root):
    out={}
    def walk(occs,depth):
        for o in occs:
            if (o.isReferencedComponent and 'PST-A-' not in o.name) or depth>5: out[o.fullPathName]=o
            else: walk(o.childOccurrences,depth+1)
    walk(root.occurrences,0)
    return out
def capture(name, ids):
    app=adsk.core.Application.get()
    d=adsk.fusion.Design.cast(app.activeProduct)
    spec=json.load(open(SP+'spec_'+name+'.json'))
    resf=SP+'res_'+name+'.json'
    res=json.load(open(resf)) if os.path.exists(resf) else {}
    occ=leaves(d.rootComponent)
    vp=app.activeViewport
    for st in spec:
        if st['id'] not in ids: continue
        show=set(st['show'])
        for p,o in occ.items():
            want = p in show
            if o.isLightBulbOn!=want: o.isLightBulbOn=want
        mn=[1e9]*3; mx=[-1e9]*3
        for p in show:
            bb=occ[p].boundingBox
            for i,(a,b) in enumerate(((bb.minPoint.x,bb.maxPoint.x),(bb.minPoint.y,bb.maxPoint.y),(bb.minPoint.z,bb.maxPoint.z))):
                if b-a>1e-6: mn[i]=min(mn[i],a); mx[i]=max(mx[i],b)
        c=[(mn[i]+mx[i])/2 for i in range(3)]
        dv=st['view']; k=100
        cam=vp.camera
        cam.cameraType=adsk.core.CameraTypes.OrthographicCameraType
        cam.target=adsk.core.Point3D.create(*c)
        cam.eye=adsk.core.Point3D.create(c[0]+dv[0]*k,c[1]+dv[1]*k,c[2]+dv[2]*k)
        cam.upVector=adsk.core.Vector3D.create(0,0,1)
        cam.isSmoothTransition=False
        vp.camera=cam
        vp.fit()
        vp.refresh()
        fn=SP+st['id']+'.png'
        vp.saveAsImageFile(fn,vp.width,vp.height)
        pts={}
        for key,paths in st['new'].items():
            pl=[]
            for p in paths:
                if isinstance(p,list): q=adsk.core.Point3D.create(p[0]/10,p[1]/10,p[2]/10)
                else:
                    bb=occ[p].boundingBox
                    q=adsk.core.Point3D.create(bb.maxPoint.x if st.get('rim') else (bb.minPoint.x+bb.maxPoint.x)/2,(bb.minPoint.y+bb.maxPoint.y)/2,(bb.minPoint.z+bb.maxPoint.z)/2)
                v=vp.modelToViewSpace(q)
                pl.append([v.x,v.y])
            pts[key]=pl
        res[st['id']]={'img':st['id']+'.png','vp':[vp.width,vp.height],'pts':pts}
        json.dump(res,open(resf,'w'),indent=0)
def restore():
    app=adsk.core.Application.get()
    d=adsk.fusion.Design.cast(app.activeProduct)
    for o in leaves(d.rootComponent).values():
        if not o.isLightBulbOn: o.isLightBulbOn=True
def thumbs(name, items, view=(1,-1,0.8)):
    app=adsk.core.Application.get(); d=adsk.fusion.Design.cast(app.activeProduct)
    occ=leaves(d.rootComponent); vp=app.activeViewport
    for o in occ.values():
        if o.isLightBulbOn: o.isLightBulbOn=False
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
        o.isLightBulbOn=False
def explode(name, ids):
    app=adsk.core.Application.get(); d=adsk.fusion.Design.cast(app.activeProduct)
    occ=leaves(d.rootComponent)
    for st in json.load(open(SP+'spec_'+name+'.json')):
        for p,dz in st.get('moves',{}).items():
            o=occ[p]; t=o.transform2
            v=t.translation; v.z=v.z+dz/10; t.translation=v
            o.transform2=t
    capture(name, ids)
