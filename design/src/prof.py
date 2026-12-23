import sys,time; sys.path.insert(0,'/home/claude/apps/Beetbox/design/src')
from chars import *
reset(2,24); lights('morning'); C=beet('morning')
vis=[]
for l in C.layers: vis+=l['objs']
f=C.faces[0]; body=f['mouth']['m'][0]; vis=vis+f['eyes']['open']+f['mouth']['m']
s=bpy.context.scene
def go(n):
    t=time.time(); render('/tmp/p.png',vis); print('T',n,round(time.time()-t,1),flush=True)
go('first'); go('second')
for m in bpy.data.materials:
    b=m.node_tree.nodes.get('Principled BSDF')
    if b: b.inputs['Subsurface Weight'].default_value=0
go('no sss')
s.cycles.max_bounces=3; s.cycles.diffuse_bounces=2; go('b3')
s.cycles.samples=1; go('1spp')
ms=clay('zz','#ff0000')
