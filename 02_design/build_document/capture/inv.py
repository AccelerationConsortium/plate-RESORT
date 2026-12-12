import adsk.core, adsk.fusion, json, re
SP='C:/path/to/capture/work/'
def inv(name):
    app=adsk.core.Application.get()
    d=adsk.fusion.Design.cast(app.activeProduct)
    out=[]
    def walk(occs,depth):
        for o in occs:
            if (o.isReferencedComponent and 'PST-A-' not in o.name) or depth>5:
                bb=o.boundingBox
                m=re.search(r'[A-Z]{3}(-A)?-\d{4}',o.name)
                out.append({'pn':m.group(0) if m else o.component.partNumber,'path':o.fullPathName,
                  'min':[bb.minPoint.x*10,bb.minPoint.y*10,bb.minPoint.z*10],'max':[bb.maxPoint.x*10,bb.maxPoint.y*10,bb.maxPoint.z*10]})
            else:
                walk(o.childOccurrences,depth+1)
    walk(d.rootComponent.occurrences,0)
    vp=app.activeViewport
    json.dump({'occ':out,'vp':[vp.width,vp.height]},open(SP+'inv_'+name+'.json','w'),indent=0)
