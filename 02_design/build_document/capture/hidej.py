import adsk.core, adsk.fusion
FOLD=['isJointsFolderLightBulbOn','isJointOriginsFolderLightBulbOn','isSketchFolderLightBulbOn','isConstructionFolderLightBulbOn']
def own_comps(r):
    out=[r]
    def walk(occs):
        for o in occs:
            if o.isReferencedComponent: continue
            out.append(o.component); walk(o.childOccurrences)
    walk(r.occurrences)
    return out
def hide():
    d=adsk.fusion.Design.cast(adsk.core.Application.get().activeProduct)
    n=0; bad=[]
    for c in own_comps(d.rootComponent):
        for f in FOLD:
            if getattr(c,f): setattr(c,f,False)
        for j in list(c.joints)+list(c.jointOrigins)+list(c.asBuiltJoints):
            if j.isLightBulbOn:
                try:
                    j.isLightBulbOn=False; n+=1
                except RuntimeError:
                    bad.append(j.name)
    return n,bad
