"""Blender 5.2 Cycles product renders of the Rev G station, units mm.

Run home_e.sh at the repo root after exporting the FreeCAD meshes. The pigtail
views are parametrically drawn assembly illustrations, not vendor photographs.
No workstation paths are recorded in the output. See docs/home/antenna.md.
"""
import bpy, json, math, struct, sys
from math import pi, radians, cos, sin, tan, sqrt
from mathutils import Quaternion, Vector
from pathlib import Path
import numpy as np
from bpy_extras.object_utils import world_to_camera_view

args=sys.argv[sys.argv.index('--')+1:]
work,out=map(lambda a:Path(a).resolve(),args[:2])
mode, width, samples = args[2], int(args[3]), int(args[4])
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.samples=samples
s.cycles.seed=23
s.cycles.max_bounces=10
s.cycles.transmission_bounces=7
s.cycles.diffuse_bounces=3
s.cycles.glossy_bounces=6
s.cycles.use_denoising=True
s.cycles.adaptive_threshold=.012 if width>1350 else .05
s.render.resolution_percentage=100
s.render.resolution_x=width
s.render.resolution_y=round(width*{'lead':.755,'stack':.55,'closed':.80,'open':1.09,'board':.845,'field':.72,'exploded':1.13}.get(mode,.75))
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.render.image_settings.file_format='JPEG' if out.suffix in ['.jpg','.jpeg'] else 'PNG'
s.render.image_settings.quality=97
s.render.use_stamp=False
s.render.filepath=str(out)
s.world=bpy.data.worlds.new('Overcast skylight')
s.world.use_nodes=True
sky=s.world.node_tree.nodes.get('Background')
sky.inputs[0].default_value=(.46,.57,.73,1)
sky.inputs[1].default_value=.31
prefs=bpy.context.preferences.addons['cycles'].preferences
for engine in ('METAL','OPTIX','HIP','CUDA'):
    if width>1280 and engine in {d[0] for d in prefs.get_device_types(bpy.context)}:
        prefs.compute_device_type=engine
        if engine=='METAL':prefs.kernel_optimization_level='OFF'
        prefs.refresh_devices()
        if any(d.type==engine for d in prefs.devices):
            for d in prefs.devices:d.use=d.type==engine
            s.cycles.device='GPU'
            break

def finish(name,color,rough=.42,metal=0,grain=.009,freq=12,printed=False):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    t=m.node_tree
    bs=t.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*color,1)
    bs.inputs['Metallic'].default_value=metal
    bs.inputs['Roughness'].default_value=rough
    tex=t.nodes.new('ShaderNodeTexCoord').outputs['Object']
    noise=t.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value=freq
    noise.inputs['Detail'].default_value=2
    t.links.new(tex,noise.inputs[0])
    def bump(signal,z,amount,normal=None):
        n=t.nodes.new('ShaderNodeBump')
        n.inputs['Strength'].default_value=amount
        n.inputs['Distance'].default_value=z
        t.links.new(signal,n.inputs['Height'])
        if normal:t.links.new(normal,n.inputs['Normal'])
        return n.outputs[0]
    normal=bump(noise.outputs['Fac'],grain,.55)
    if printed:
        axis=t.nodes.new('ShaderNodeSeparateXYZ')
        t.links.new(tex,axis.inputs[0])
        scale=t.nodes.new('ShaderNodeMath');scale.operation='MULTIPLY'
        scale.inputs[1].default_value=2*pi/.16
        t.links.new(axis.outputs['Z'],scale.inputs[0])
        wave=t.nodes.new('ShaderNodeMath');wave.operation='SINE'
        t.links.new(scale.outputs[0],wave.inputs[0])
        normal=bump(wave.outputs[0],.026,.3,normal)
        ao=t.nodes.new('ShaderNodeAmbientOcclusion')
        ao.only_local=True;ao.samples=5
        ao.inputs['Distance'].default_value=2.2
        ao.inputs['Color'].default_value=(*color,1)
        t.links.new(ao.outputs['Color'],bs.inputs['Base Color'])
    t.links.new(normal,bs.inputs['Normal'])
    return m
sea=finish('PETG • Deep teal',(.008,.126,.132),.445,0,.026,6,True)
flax=finish('PETG • Warm stone',(.77,.705,.584),.47,0,.053,6.7,True)
steel=finish('Brushed stainless',(.53,.56,.59),.27,.94,.006)
gold=finish('Gold plated brass',(.92,.485,.082),.239,.965,.0035,29)
matt=finish('Machined brass',(.79,.399,.066),.295,.94,.0043,20)
ptfe=finish('PTFE',(.88,.867,.801),.37)
black=finish('Dark interior',(.003,.004,.006),.62)
tin=finish('Bright terminations',(.74,.75,.75),.227,.95,.002,30)
solder=finish('Reflow',(.44,.46,.47),.26,.93,.003)
fr4=finish('Epoxy and glass',(.19,.15,.073),.59)
ink=finish('Legend',(.80,.84,.72),.46)
mask=finish('Solder mask',(.008,.119,.055),.36,.05,.005,27)
rubber=finish('Radome',(.011,.014,.018),.454,.018,.012,12)
grip=finish('Elastomer',(.016,.020,.023),.35,.095,.015,21)
jacket=finish('Microcoax',(.029,.031,.033),.35,.012,.005,21)
shrink=finish('Strain relief',(.011,.013,.017),.452,.045,.006,22)
seal=finish('Neutral cure silicone',(.053,.066,.075),.33,.02,.012)
pipe=finish('Clear acrylic',(.95,.985,.98),.12,0,.001)
pipe.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value=.955
pipe.node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value=1.49

def obj(name,data=None):
    ob=bpy.data.objects.new(name,data);s.collection.objects.link(ob)
    return ob
def bevel(ob,w,n=3):
    if w:
        m=ob.modifiers.new('Edge glint','BEVEL')
        m.limit_method='ANGLE';m.angle_limit=.4;m.width=w;m.segments=n
        m.harden_normals=True
    return ob
def pose(o,parent,xyz=(0,0,0),rot=(0,0,0)):
    o.parent=parent;o.location=xyz;o.rotation_euler=rot
    return o
def aim(ob,target):
    ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
def light(name,xyz,target,wh,power,color):
    data=bpy.data.lights.new(name,'AREA')
    data.shape='RECTANGLE';data.size,data.size_y=wh
    data.energy=power;data.color=color
    o=obj(name,data);o.location=xyz;aim(o,target);return o
def studio(center,eye,size,foot=0,scale=1,lens=73,floor=(.016,.024,.037),back=.92):
    # Light positions relative to the scene center. Size is the field width at center.
    bpy.ops.mesh.primitive_plane_add(size=size*15,location=(0,0,foot-.015))
    ground=bpy.context.object
    ground.data.materials.append(finish('Basalt',floor,.56,.05,.019*scale,7.6/scale))
    def source(name,p,w,pow,c):
        return light(name,Vector(p)*scale+Vector(center),center,tuple(v*scale for v in w),pow*scale**2,c)
    source('Key',(-108,-84,114),(120,88),220000,(1,.896,.78))
    source('Vertical return',(-127,88,54),(100,15),114000,(.76,.882,1))
    source('Cool edge',(18,134,89),(135,31),158000*back,(.61,.78,1))
    source('Specular box',(90,-33,116),(37,63),95000,(1,.96,.874))
    source('Rake',(164,-42,42),(24,97),77000,(.73,.87,1))
    source('Fill',(-17,-155,39),(74,29),57000,(.73,.88,1))
    cam=obj('Tilt shift',bpy.data.cameras.new('Macro objective'))
    cam.location=Vector(eye).normalized()*size*lens/36+Vector(center)
    aim(cam,center)
    cam.data.lens=lens;cam.data.clip_start=.025;cam.data.clip_end=12000
    s.camera=cam
    bpy.context.view_layer.update()
    return cam
def mesh_object(name,mat,verts,faces,parent,smooth=False):
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces)
    mesh.materials.append(mat);mesh.update()
    if smooth:
        for f in mesh.polygons:f.use_smooth=True
    return pose(obj(name,mesh),parent)
def cyl(parent,loc,r,h,mat,n=96,rim=.03,rot=(0,0,0),name='Turned detail'):
    bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=h)
    ob=bpy.context.object;ob.name=name;ob.data.materials.append(mat)
    for f in ob.data.polygons:f.use_smooth=n>12 and abs(f.normal.z)<.1
    bevel(ob,rim)
    return pose(ob,parent,loc,rot)
def box(parent,loc,size,mat,rim=.05,name='Moulding'):
    bpy.ops.mesh.primitive_cube_add(size=2)
    ob=bpy.context.object;ob.name=name
    for v in ob.data.vertices:
        for i in range(3):v.co[i]*=.5*size[i]
    ob.data.materials.append(mat);bevel(ob,rim,4)
    return pose(ob,parent,loc)
def part(parent,loc=(0,0,0),rot=(0,0,0),name='Part'):
    return pose(obj(name),parent,loc,rot)
def tube(parent,r,ri,z1,z2,mat,rim=.035,hexagon=False,sweep=2*pi,start=0,n=144,name='Turned ring'):
    verts=[];faces=[]
    complete=abs(sweep-2*pi)<1e-6
    for j,(rad,z) in enumerate([(ri,z1),(r,z1),(r,z2),(ri,z2)]):
        for k in range(n+1):
            a=k*sweep/n+start
            q=rad/cos(((a+pi/6)%(pi/3))-pi/6) if hexagon and j in (1,2) else rad
            verts.append((q*cos(a),q*sin(a),z))
    # Wrap every closed profile, reserving the duplicate seam for partial arcs only.
    for j in range(4):
        for k in range(n):
            kk=(k+1)%n if complete else k+1
            b=(n+1)*j;c=(n+1)*((j+1)%4)
            faces.append((b+k,b+kk,c+kk,c+k))
    if not complete:
        faces.extend([(0,n+1,2*(n+1),3*(n+1)),(4*n+3,3*n+2,2*n+1,n)])
    ob=mesh_object(name,mat,verts,faces,parent)
    for f in ob.data.polygons:
        if f.index//n==3 or (not hexagon and f.index//n==1): f.use_smooth=True
    return bevel(ob,rim)
def lathe(parent,levels,mat,n=112,name='Ferrule'):
    verts=[];faces=[]
    for rr,z in levels:
        verts.extend([(rr*cos(2*pi*k/n),rr*sin(2*pi*k/n),z) for k in range(n)])
    for j in range(len(levels)-1):
        for k in range(n):
            a=j*n+k;b=j*n+(k+1)%n
            faces.append((a,b,b+n,a+n))
    faces.extend([list(reversed(range(n))),list(range(n*(len(levels)-1),n*len(levels)))])
    ob=mesh_object(name,mat,verts,faces,parent)
    for f in ob.data.polygons:f.use_smooth=len(f.vertices)==4
    return ob
def wire(parent,path,r,mat,name='Cable'):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.resolution_u=32
    c.bevel_depth=r;c.bevel_resolution=8
    spl=c.splines.new('POLY');spl.points.add(len(path)-1)
    for p,co in zip(spl.points,path):p.co=(*co,1)
    c.materials.append(mat)
    return pose(obj(name,c),parent)
def plug(parent):
    # Looking into the plug, split spring fingers surround the white insulator.
    cyl(parent,(0,0,.215),1.415,.43,tin,96,.052)
    box(parent,(0,.79,.43),(2.0,1.8,.80),tin,.13)
    box(parent,(0,2.70,.755),(1.66,2.76,1.26),tin,.215)
    for y in (1.80,2.76,3.79):
        cyl(parent,(0,y,.791),.886,.55,tin,52,.055,(pi/2,0,0))
    for x in (-.26,.26):box(parent,(x,2.66,1.407),(.49,2.53,.126),tin,.057)
    tube(parent,1.37,.99,.40,.98,tin,.036)
    for k in range(6):
        a=(k+.032)*pi/3
        tube(parent,1.33,1.085,.96,1.845,tin,.025,False,.933*pi/3,a,24)
        tube(parent,1.39,1.02,1.81,1.977,tin,.027,False,.933*pi/3,a,24)
    tube(parent,.954,.442,.55,1.52,ptfe,.038)
    tube(parent,.443,.24,.64,1.578,gold,.019)
    cyl(parent,(0,0,.759),.247,.15,black,rim=.02)
    for a in (0,pi):tube(parent,.392,.24,1.555,1.684,gold,.014,False,.94*pi,a+.03*pi,42)
    cyl(parent,(0,4.02,.796),.712,.86,shrink,64,.073,(pi/2,0,0))
def jack(parent,stack=False):
    # +Z out of case, z=0 shoulder. Modelled 11 mm field of 1/4-36 UNS thread.
    tube(parent,4.50,1.33,-3.10,0,gold,.16,True,name='Rear flats')
    tube(parent,2.42,1.12,-3.56,-3.02,matt,.04)
    lathe(parent,[(.864,-9.6),(.905,-9.57),(.916,-8.7),(.974,-8.22),(1.24,-7.58),(1.36,-7.33),
               (1.367,-3.31),(1.29,-3.22)],shrink)
    tube(parent,1.45,1.23,-4.06,-2.71,gold,.029)
    tube(parent,2.839,2.303,-.04,10.885,gold,.042)
    tube(parent,2.842,2.295,10.57,11.0,gold,.056)
    tube(parent,2.294,1.936,9.33,10.56,gold,.027)
    tube(parent,1.936,.662,8.5,10.52,ptfe,.036)
    tube(parent,.653,.459,8.5,10.46,matt,.021)
    cyl(parent,(0,0,8.719),.459,.027,black,rim=0)
    for aa in [0,pi]:tube(parent,.646,.46,10.44,10.543,gold,.017,False,.91*pi,aa+.045*pi,46)
    lead=25.4/36
    verts=[];faces=[];n=148
    for j in range(n*14+1):
        a=2*pi*j/n;zp=.55+lead*j/n
        amp=min(1,j/78,(n*14-j)/78)
        for z,r in ((-.29,2.815),(-.055,2.815+.36*amp),(.055,2.815+.36*amp),(.29,2.815)):
            verts.append((r*cos(a),r*sin(a),zp+z))
        if j:
            for k in range(3):
                b=4*(j-1)+k
                faces.append((b,b+4,b+5,b+1))
    thread=mesh_object('SMA external thread, 36 TPI',gold,verts,faces,parent)
    for e in thread.data.polygons:e.use_smooth=False
    w=3.0 if stack else .46
    tube(parent,4.74,3.29,w,w+.50,gold,.045,name='Washer')
    nut=tube(parent,4.0,3.18,w+.50,w+2.5,gold,.146,True,name='Retaining nut')
    nut.rotation_euler.z=.23
    if stack:
        tube(parent,4.70,3.285,2.4,3.0,seal,.11,name='Exterior sealing washer')
def whip(parent,b=5.05):
    tube(parent,4.75,3.238,b,b+8.10,gold,.165,True,name='SMA male nut')
    # Matching internal screw profile, rendered in the unplugged view only.
    if b>12:
        verts=[];faces=[];n=104
        for j in range(6*n+1):
            a=2*pi*j/n; axial=.46+(25.4/36)*j/n
            for dr,dz in [(3.26,-.29),(2.901,-.063),(2.901,.063),(3.26,.29)]:
                verts.append((dr*cos(a),dr*sin(a),b+axial+dz))
            if j:
                for k in range(3):
                    v=(j-1)*4+k
                    faces.append((v,v+1,v+5,v+4))
        mesh_object('Internal thread, 36 TPI',matt,verts,faces,parent)
    cyl(parent,(0,0,b+7.6),3.84,1.23,gold,rim=.08)
    cyl(parent,(0,0,b+4.95),2.262,2.55,ptfe,rim=.045)
    cyl(parent,(0,0,b+2.75),.438,3.08,gold,rim=.097)
    radome=part(parent,(0,0,1.16))
    radome.scale=(1.285,1.285,1.0)
    lathe(radome,[(4.67,b+6.94),(5.04,b+7.05),(5.34,b+7.35),(5.45,b+7.75),
                 (5.45,b+20.75),(5.31,b+21.69),(4.98,b+22.75),(4.06,b+23.33),
                 (3.54,b+25.23),(3.28,b+27.0),(2.69,b+29.21),(2.47,b+36),
                 (1.985,b+164.4),(2.12,b+164.77),(2.14,b+168.25),(2.01,b+169.2),
                 (1.16,b+169.87),(.28,b+170)],rubber)
    for i in range(9):cyl(radome,(0,0,b+9.2+i*1.198),5.624,.49,grip,96,.147)
    for i in range(64):
        a=i*2*pi/64;r=5.41
        q=box(radome,(r*cos(a),r*sin(a),b+14.15),(.22,.23,12.05),grip,.088)
        q.rotation_euler.z=a
def bezier(a,b,c,d,n=72):
    t=np.linspace(0,1,n+1)[:,None]
    return (1-t)**3*a + 3*t*(1-t)**2*b + 3*t*t*(1-t)*c + t**3*d
def lead_scene():
    p=part(None,(-11.91,-11.66,.018),(0,0,.40),'U.FL cable plug')
    plug(p)
    q=part(None,(12.89,-9.2,4.76),(pi/2,0,-.45),'SMA female bulkhead')
    jack(q)
    bpy.context.view_layer.update()
    start=p.matrix_world@Vector((0,4.2,.796))
    end=q.matrix_world@Vector((0,0,-9.1))
    pa=np.array(start);pe=np.array(end)
    def loop(y):
        co=np.array((-3,y,.59))
        return np.vstack((
          bezier(pa,pa+[-6.5,15.42,-.26],co+[-12.1,0,0],co,120)[:-1],
          bezier(co,co+[12.30,0,0],pe+[5.9,12.24,-3.0],pe,120)))
    a,b=8,33
    for i in range(36):
        m=(a+b)/2;path=loop(m)
        length=4.2+9.1+11+np.linalg.norm(np.diff(path,axis=0),axis=1).sum()
        if length<100:a=m
        else:b=m
    print('Illustrated overall cable path',length,'mm. Peak y',m,flush=True)
    wire(None,path,.565,jacket,'50 ohm coax')
    studio((1.05,1.15,2.5),(-.28,-1,1.17),53.1,scale=.303,lens=79,floor=(.025,.040,.055))
def stack_scene():
    # Rear of the panel at x=0. The visible front half of the wall has been cut away.
    q=part(None,(0,0,9.0),(0,pi/2,0),'Installed bulkhead')
    jack(q,True)
    wall=box(None,(1.2,7.3,10.0),(2.40,15.76,20),sea,.14)
    bpy.context.view_layer.objects.active=wall
    bpy.ops.object.modifier_apply(modifier=wall.modifiers[0].name)
    tool=cyl(None,(1,0,9.0),3.30,9,black,rim=0,rot=(0,pi/2,0))
    op=wall.modifiers.new('Panel hole','BOOLEAN')
    op.operation='DIFFERENCE';op.solver='EXACT';op.object=tool
    bpy.context.view_layer.objects.active=wall
    bpy.ops.object.modifier_apply(modifier=op.name)
    bpy.data.objects.remove(tool,do_unlink=True);bevel(wall,.05)
    wire(None,bezier([-35,1,6],[-24,-3,8],[-18,0,9],[-9.4,0,9]),.565,jacket)
    whip(q,18.5)
    studio((7.3,0,9.0),(-.775,-1,.29),45.9,scale=.318,lens=92,floor=(.022,.031,.043))
def render():
    bpy.context.view_layer.update()
    bpy.ops.render.render(write_still=True)
if mode=='lead':lead_scene();render()
elif mode=='stack':stack_scene();render()

def electronics(parent,origin=(11,57,24.8)):
    mount=part(parent,origin,name='KiCad populated assembly')
    pw,ph,thick=38,54,1.60
    # Preserve the project-relative models, vertex normals and every placement.
    with (work/'home.glb').open('rb') as f:
        assert f.read(4)==b'glTF';f.seek(12)
        glb=json.loads(f.read(struct.unpack('<II',f.read(8))[0]))
        buf=f.read(struct.unpack('<II',f.read(8))[0])

    def stream(k):
        a=glb['accessors'][k];v=glb['bufferViews'][a['bufferView']]
        off=v.get('byteOffset',0)+a.get('byteOffset',0)
        if a['type']=='SCALAR':
            return np.frombuffer(buf,{5123:'<u2',5125:'<u4'}[a['componentType']],a['count'],off)
        assert a['type']=='VEC3' and v.get('byteStride',12)==12
        return np.frombuffer(buf,'<f4',3*a['count'],off).reshape((-1,3))[:,[0,2,1]]*[1,-1,1]
    def appearance(k):
        r,g,b,_=glb['materials'][k]['pbrMetallicRoughness']['baseColorFactor']
        if r>.55 and g>.32 and b<.07:return gold
        if max(r,g,b)-min(r,g,b)<.1 and r<.12:
            return finish('Molding',(.014,.016,.018),.44,.026,.006)
        if .34<r<=.71 and abs(r-g)<.025 and abs(b-g)<.11:return tin
        if abs(r-.12)<.03 and .03<=b<.06:
            return finish('MLCC',(.31,.15,.073),.40,.035,.004)
        if r>.4 and g<.02 and b<.02:
            return finish('Module solder mask',(.34,.009,.009),.35,.05,.004)
        return finish('Package finish',(r,g,b),.41,.044,.003)
    pal=[appearance(k) for k in range(len(glb['materials']))]
    # KiCad GLB contains the physical pad apertures. Set the copper under the green
    # resist from the corresponding plot so the mask has real trace relief.
    t=mask.node_tree;bs=t.nodes.get('Principled BSDF')
    art=t.nodes.new('ShaderNodeTexImage')
    art.image=bpy.data.images.load(str(work/'cu.png'))
    art.image.colorspace_settings.name='Non-Color';art.extension='EXTEND'
    blend=t.nodes.new('ShaderNodeMixRGB')
    blend.inputs[1].default_value=(.005,.107,.058,1)
    blend.inputs[2].default_value=(.002,.035,.025,1)
    t.links.new(art.outputs[0],blend.inputs[0]);t.links.new(blend.outputs[0],bs.inputs['Base Color'])
    relief=t.nodes.new('ShaderNodeBump');relief.invert=True
    relief.inputs['Strength'].default_value=.54;relief.inputs['Distance'].default_value=.018
    t.links.new(art.outputs[0],relief.inputs['Height'])
    t.links.new(bs.inputs['Normal'].links[0].from_socket,relief.inputs['Normal'])
    t.links.new(relief.outputs[0],bs.inputs['Normal'])
    # The contact pads are bare. Match the six exported J2 land centers
    # specifically, so no weather sensor termination receives the same finish.
    j2={(17.80+u,2.30+v) for u in (-1.27,0,1.27) for v in (-.635,.635)}
    bare=set()
    def assembly(ref,part):
        xyz=[];normal=[];faces=[];slots=[];materials=[];start=0
        kind=ref.split('_')[-1]
        for group in part['primitives']:
            attr=group['attributes'];pos=stream(attr['POSITION'])*1000
            xyz.append(pos);normal.append(stream(attr['NORMAL']))
            idx=stream(group['indices']).astype('i4').reshape((-1,3))
            faces.append(idx+start);start+=len(pos)
            mat={'copper':tin,'via':tin,'silkscreen':ink,'soldermask':mask,
                 'PCB':fr4,'pad':solder}.get(kind,pal[group['material']])
            if kind=='pad':
                cx,cy,_=pos.mean(0)
                for tx,ty in j2:
                    if abs(cx-tx)<.045 and abs(-cy-ty)<.045:
                        mat=gold
                        bare.add((tx,ty))
                        break
            if mat not in materials:materials.append(mat)
            slots.append(np.full(len(idx),materials.index(mat),dtype='i4'))
        points=np.vstack(xyz).astype('f4');faces=np.vstack(faces)
        mesh=bpy.data.meshes.new(ref)
        mesh.vertices.add(len(points));mesh.vertices.foreach_set('co',points.ravel())
        mesh.loops.add(faces.size);mesh.loops.foreach_set('vertex_index',faces.ravel())
        mesh.polygons.add(len(faces));mesh.polygons.foreach_set('loop_start',np.arange(0,faces.size,3,dtype='i4'))
        for mat in materials:mesh.materials.append(mat)
        mesh.polygons.foreach_set('material_index',np.concatenate(slots))
        mesh.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
        mesh.update();mesh.normals_split_custom_set_from_vertices(np.vstack(normal).tolist())
        if kind=='soldermask':
            uv=mesh.uv_layers.new(name='Front copper')
            tex=points[:,:2]/np.array((pw,ph),dtype='f4')
            tex[:,1]+=1;uv.data.foreach_set('uv',tex[faces.ravel()].ravel())
        return mesh,points
    children=glb['nodes'];parts={};populated=[]
    for i in children[0]['children']:
        node=children[i]
        if 'children' in node:
            assert len(node['children'])==1
            ref=node['name'];m=children[node['children'][0]]['mesh']
        else:
            m=node['mesh'];ref=glb['meshes'][m]['name']
        mesh,points=assembly(ref,glb['meshes'][m])
        if ref.endswith('_PCB'):
            extent=points.max(0)-points.min(0)
            assert np.max(abs(extent[:2]-[pw,ph]))<.01 and abs(extent[2]-thick)<.15
            lift=.5*(thick-float(extent[2]))-float(points[:,2].min())
        x,y,z=node.get('translation',(0,0,0))
        qx,qy,qz,qw=node.get('rotation',(0,0,0,1))
        if 'children' in node:parts[ref]=(x*1000,z*1000)
        for unit in (mount,):
            ob=obj(ref,mesh);ob.parent=unit;ob.location=(x*1000,-z*1000,y*1000)
            populated.append(ob)
            ob.rotation_mode='QUATERNION';ob.rotation_quaternion=Quaternion((qw,qx,-qz,qy))
        if ref=='U1':
            # White IPEX dielectric on Ebyte's STEP must land in the same
            # quadrant as the top-view pin diagram rotated 90 degrees.
            socket=[stream(g['attributes']['POSITION']) for g in glb['meshes'][m]['primitives']
                    if min(glb['materials'][g['material']]['pbrMetallicRoughness']['baseColorFactor'][:3])>.97]
            pts=np.vstack(socket)
            center=Vector((pts.max(0)+pts.min(0))*500)
            port=ob.rotation_quaternion@center+ob.location
            assert port.x>parts[ref][0]+6 and -port.y>parts[ref][1]+3,port
            print('IPEX housing center from board datum',round(port.x,3),round(-port.y,3))
        if ref=='J1':
            front=points@np.array(ob.rotation_quaternion.to_matrix()).T
            reach=ph+front[:,1].min()+ob.location.y
            assert abs(parts[ref][0]-24)<.05 and abs(reach+.9)<.05,reach
            print('USB shell overhang',round(-reach,3))

    for ob in populated:ob.location.z+=lift
    print('Models instantiated',len(parts),'PCB base offset',lift,flush=True)
    assert bare==j2, j2-bare
    expected={ref+str(i) for ref,n in [('C',26),('D',3),('L',1),('R',34),('U',13),
                                      ('Q',3),('J',5)] for i in range(1,n+1)}-{'J2'}
    assert set(parts)==expected, set(parts)^expected
    for ref,xy in [('U1',(18.1,12.35)),('J5',(5,24.2)),('D1',(2.08,18.64)),('D3',(6.65,18.64))]:
        assert np.allclose(parts[ref],xy,atol=.20), (ref,parts[ref])

    return parts

def from_srgb(col):
    f=[int(col.strip('#')[i:i+2],16)/255 for i in (0,2,4)]
    return tuple((k/12.92 if k<=.04045 else ((k+.055)/1.055)**2.4) for k in f)
def casing(parent,opened=False,whip_on=True,solar=False,explode=False):
    catalogue=work/'meshes'
    rows=json.loads((catalogue/'index.json').read_text())
    palette={}
    def tint(row):
        name=row['name'];g=row['group']
        if name=='Cover':return flax
        if name=='Tray':return sea
        if name=='Pole':return galv()
        if g=='Mount':return grip
        if g=='Magnet' or g=='Screws':return steel
        if g=='Optics':
            if name=='RX' and not explode:
                active=pipe.copy()
                node=active.node_tree.nodes['Principled BSDF']
                node.inputs['Emission Color'].default_value=(.025,.72,.136,1)
                node.inputs['Emission Strength'].default_value=.43
                active.name='Acrylic • illustrative RX indication'
                return active
            return pipe
        if g=='RF':
            if name in ('UFL','UFLCap'):return tin
            if name=='Gasket':return seal
            if name=='Coax':return jacket
            if name=='Crimp':return shrink
            if name=='Insulator':return ptfe
            if name in ('WhipBase','Grip'):return grip
            if name=='Whip':return rubber
            return gold
        if g=='Seals':return seal
        key=g+row['color']
        if key not in palette:
            col=from_srgb(row['color'])
            if g=='Print':m=finish('PETG • '+name,col,.43,0,.022,7,True)
            elif g=='Cell':m=finish('Pack • '+name,col,.445,.268,.021)
            elif g=='Harness':m=finish('Harness • '+name,col,.445,.046,.01,12)
            elif g=='Solar':m=finish('PV • '+name,col,.251,.275,.005)
            else:m=finish('Detail • '+name,col,.45,.06,.006)
            palette[key]=m
        return palette[key]
    nodes={}
    for row in rows:
        name=row['name'];g=row['group']
        is_lid=name in ('Cover','Hood') or name.startswith('LidScrew') or g=='Optics'
        if g=='PCBA':continue
        if g=='Mount' and mode not in ('pole','pole_full','pole_side','saddle'):continue
        if name.startswith('Saddle') and mode not in ('pole','pole_full','pole_side','saddle','exploded'):continue
        if opened and is_lid:continue
        if mode in ('field','closed') and g=='Harness' and name!='SolarTail':continue
        if g=='Solar' and not solar:continue
        if not whip_on and name in ('AntennaNut','CenterPin','WhipBase','Grip','Whip'):continue
        if explode and g=='Harness':continue
        path=catalogue/row['file']
        bpy.ops.wm.stl_import(filepath=str(path))
        o=bpy.context.object;o.name=name
        mat=tint(row);o.data.materials.append(mat)
        if g in ('RF','Optics','Screws','Harness'):
            for f in o.data.polygons:f.use_smooth=True
            o.data.set_sharp_from_angle(angle=.42)
        if g in ('Screws','Print','Optics') or name in ('Shoulder','Nut','Washer','AntennaNut'):
            bevel(o,.057 if g=='Print' else .037,3)
        o.parent=parent
        if explode:
            if is_lid:o.location.z+=154.0
            elif name.startswith('PCBScrew'):o.location.z+=80
            elif name.startswith(('Deck','DeckScrew')):o.location.z+=44
            elif g=='Cell':o.location.z+=24;o.location.x-=54
            elif name in ('Coax','UFL','UFLCap'):o.hide_render=True
        nodes[name]=o
    print('CAD mesh count',len(nodes),flush=True)
    return nodes
def frame(objects,eye,lens=73,margin=1.12,foot=0,floor=(.013,.023,.035),back=.93):
    bpy.context.view_layer.update()
    # Frame the mesh silhouettes, allowing for the long 170 mm external whip.
    worlds=[]
    for ob in objects:
        if ob.type!='MESH' or ob.hide_render:continue
        xyz=np.empty(len(ob.data.vertices)*3,dtype='f4')
        ob.data.vertices.foreach_get('co',xyz)
        T=np.array(ob.matrix_world)
        worlds.append(xyz.reshape((-1,3))@T[:3,:3].T+T[:3,3])
    pts=np.vstack(worlds)
    direction=Vector(eye).normalized()
    axes=np.array((-direction).to_track_quat('-Z','Y').to_matrix())
    local=pts@axes
    center=(local.min(0)+local.max(0))/2
    span=local.max(0)-local.min(0)
    aspect=s.render.resolution_x/s.render.resolution_y
    field=max(span[0],span[1]*aspect)*margin
    for j in range(5):
        offset=local-center
        projected=offset[:,:2]/(1.0-offset[:,2:3]*36/(field*lens))
        bounds=np.stack((projected.min(0),projected.max(0)))
        center[:2]+=bounds.mean(0)
        span=bounds[1]-bounds[0];field=max(span[0],span[1]*aspect)*margin
    target=Vector(axes@center)
    print('Framing',target,'field width',field,'lowest',pts[:,2].min(),flush=True)
    return studio(target,eye,field,foot=foot,scale=field/206,lens=lens,floor=floor,back=back)

def galv():
    mat=finish('Zinc • satin exterior',(.43,.48,.49),.44,.67,.011,4)
    nt=mat.node_tree
    bs=nt.nodes.get('Principled BSDF')
    pos=nt.nodes.new('ShaderNodeTexCoord').outputs['Object']
    scale=nt.nodes.new('ShaderNodeVectorMath')
    scale.operation='MULTIPLY';scale.inputs[1].default_value=(1,.93,1)
    nt.links.new(pos,scale.inputs[0])
    grain=nt.nodes.new('ShaderNodeTexNoise')
    grain.inputs['Scale'].default_value=.87
    grain.inputs['Detail'].default_value=4
    nt.links.new(scale.outputs[0],grain.inputs[0])
    color=nt.nodes.new('ShaderNodeValToRGB')
    color.color_ramp.elements[0].position=.27
    color.color_ramp.elements[0].color=(.247,.26,.264,1)
    color.color_ramp.elements[1].position=.73
    color.color_ramp.elements[1].color=(.555,.57,.58,1)
    nt.links.new(grain.outputs['Fac'],color.inputs[0])
    nt.links.new(color.outputs[0],bs.inputs['Base Color'])
    return mat

def canopy():
    # A generated, out-of-focus treeline on the camera rays only.
    # Area lights and the exterior sky supply actual reflections and shadows.
    rng=np.random.default_rng(802)
    n=700
    y,x=np.mgrid[0:1:complex(n),0:1:complex(n)]
    def noise(scale):
        freqs=np.fft.fftfreq(n)*n
        k2=freqs[:,None]**2+freqs[None,:]**2
        g=np.fft.ifft2(np.fft.fft2(rng.normal(size=(n,n)))*np.exp(-k2/(scale**2))).real
        return g/np.std(g)
    v=.76*noise(2.8)+.43*noise(6.8)+.29*noise(13)+.135*noise(23)
    l=noise(3.2)
    day=np.clip((y-.31)*1.5-.28*v+.15*noise(3),0,1)**1.45
    tree=np.exp(np.clip(.61*v+.28*l,-2,1.3))[...,None]*[.143,.21,.104]
    tree+=np.maximum(0,.85*l-.48*v)[...,None]*[.085,.059,.005]
    blue=np.clip(.95+.14*noise(2.4),.35,1.3)[...,None]*[.73,1.13,1.42]
    rgb=tree*(1-day[...,None])+blue*day[...,None]
    for _ in range(152):
        cx,cy=rng.uniform(0,n,2)
        r=rng.uniform(7,34)
        rect=np.s_[max(0,int(cy-1.5*r)):int(cy+1.5*r),max(0,int(cx-1.5*r)):int(cx+1.5*r)]
        d=np.hypot(x[rect]*n-cx,(y[rect]*n-cy)*s.render.resolution_y/s.render.resolution_x)/r
        a=.034*rng.exponential()/(1+np.exp((d-1)*rng.uniform(5,23)))
        rgb[rect]+=a[...,None]*(.45+day[rect][...,None])*[1.5,1.55,1.15]
    bg=bpy.data.images.new('Canopy daylight',width=n,height=n,float_buffer=True)
    bg.colorspace_settings.name='Non-Color'
    bg.pixels.foreach_set(np.dstack((rgb,np.ones_like(x))).astype('float32').ravel())
    bg.update()
    tree=s.world.node_tree
    tex=tree.nodes.new('ShaderNodeTexImage');tex.image=bg;tex.extension='EXTEND'
    tree.links.new(tree.nodes.new('ShaderNodeTexCoord').outputs['Window'],tex.inputs[0])
    lightpath=tree.nodes.new('ShaderNodeLightPath')
    mix=tree.nodes.new('ShaderNodeMixRGB')
    mix.inputs[1].default_value=(.42,.53,.65,1)
    tree.links.new(lightpath.outputs['Is Camera Ray'],mix.inputs[0])
    tree.links.new(tex.outputs[0],mix.inputs[2])
    sky.inputs[1].default_value=.84
    tree.links.new(mix.outputs[0],sky.inputs[0])

def pole_study(unit):
    # Rotate once so the stored FreeCAD +Y (whip axis) is world +Z.
    unit.rotation_euler.x=pi/2
    unit.location=(-33,0,0)
    nodes=casing(unit)
    # Extend the short reference cylinder beyond the frame. All mounting
    # hardware and the antenna retain their assembled FreeCAD coordinates.
    for v in nodes['Pole'].data.vertices:v.co.y*=7
    nodes['Pole'].location.y=-850
    for k in ('Pole','Band1','Band2'):
        ob=nodes[k]
        for f in ob.data.polygons:f.use_smooth=True
        ob.data.set_sharp_from_angle(angle=.43)
        if k!='Pole':bevel(ob,.105)
    for k in ('SolarTail','SolarSeal','SolarPlug','PanelWire1','PanelWire2'):
        nodes[k].hide_render=True
    if mode=='saddle':
        # Ghost the skin over the discs in this view only. No holes in the CAD.
        nodes['Pole'].hide_render=True
        nickel=finish("Protected disc",(.54,.58,.61),.39,.72,.006)
        for i in range(1,5):nodes["Disc"+str(i)].data.materials[0]=nickel
        mat=sea.copy()
        nodes['Tray'].data.materials[0]=mat
        tree=mat.node_tree
        xyz=tree.nodes.new('ShaderNodeSeparateXYZ')
        tree.links.new(tree.nodes.new('ShaderNodeTexCoord').outputs['Object'],xyz.inputs[0])
        def op(kind,a,b=None):
            n=tree.nodes.new('ShaderNodeMath');n.operation=kind
            tree.links.new(a,n.inputs[0])
            if isinstance(b,(int,float)):n.inputs[1].default_value=b
            elif b is not None:tree.links.new(b,n.inputs[1])
            return n.outputs[0]
        def within(axis,center,r):
            return op('LESS_THAN',op('ABSOLUTE',op('SUBTRACT',xyz.outputs[axis],center)),r)
        central=op('MULTIPLY',within(0,33,8.3),within(1,46.2,32))
        skin=op('MULTIPLY',central,op('LESS_THAN',xyz.outputs[2],.82))
        mix=tree.nodes.new('ShaderNodeMixShader')
        tree.links.new(op('MULTIPLY',skin,.94),mix.inputs[0])
        tree.links.new(tree.nodes['Principled BSDF'].outputs[0],mix.inputs[1])
        tree.links.new(tree.nodes.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[2])
        tree.links.new(mix.outputs[0],tree.nodes['Material Output'].inputs[0])
        light('Rear softbox',(64,163,96),(0,0,45),(60,140),230000,(.8,.94,1))
    # Long lens, two close-ups plus one view of the whole whip.
    direction,tilt,point,field,ratio={
       'pole':(49,10,(0,6,49),183,.85),
       'pole_side':(99,23,(0,11,46),160,.89),
       'saddle':(143,2,(0,14,47),152,.83),
       'pole_full':(57,4,(0,1,126),204,1.58)}[mode]
    s.render.resolution_y=round(width*ratio)
    c=Vector(point)
    cam=obj('Field camera',bpy.data.cameras.new('Mounted station'))
    a,t=radians(direction),radians(tilt)
    cam.data.lens=88
    cam.data.sensor_fit='HORIZONTAL'
    cam.data.clip_start=.2;cam.data.clip_end=18000
    cam.location=c+Vector((sin(a)*cos(t),-cos(a)*cos(t),sin(t)))*field*cam.data.lens/36
    aim(cam,c)
    s.camera=cam
    s.view_settings.exposure=-.28
    canopy()
    light('Afternoon',(-105,-192,320),(0,0,82),(86,84),1278000,(1,.889,.702))
    light('Sky reflection',(188,-125,207),(10,0,65),(155,270),303000,(.79,.893,1))
    light('Soft edge',(33,220,240),(25,0,69),(70,310),540000,(.97,.982,1))
    light('Verge',(-255,65,28),(15,0,58),(85,315),126000,(.63,.81,.69))
    light('Ground',(98,-121,-120),(0,0,40),(194,185),78000,(.98,.854,.726))
    bpy.context.view_layer.update()


def station():
    unit=part(None,name='Rogi station • assembly')
    if mode in ('pole','pole_side','pole_full','saddle'):
        pole_study(unit)
    elif mode=='board':
        electronics(unit,(0,54,.02))
        unit.rotation_euler.z=radians(-51)
        frame(list(s.objects),(.12,-1,1.385),81,1.105)
    elif mode=='closed':
        unit.rotation_euler.z=radians(-51)
        casing(unit)
        electronics(unit)
        frame(list(s.objects),(-.18,-1,1.326),77,1.104,floor=(.024,.038,.056))
        light('Tip',(253,87,81),(219,109,0),(70,54),84000,(.60,.77,1))
    elif mode=='open':
        unit.rotation_euler.z=radians(-13)
        casing(unit,opened=True,whip_on=False)
        electronics(unit)
        camera=frame(list(s.objects),(.1,-1,2.45),85,1.21)
        # The SVG uses a 1192 x 1300 crop. Project real component centers
        # for checking its leader endpoints after each placement change.
        def projected(point):
            v=world_to_camera_view(s,camera,point)
            scale=max(1192/s.render.resolution_x,1300/s.render.resolution_y)
            return [round(596+(v.x-.5)*s.render.resolution_x*scale,1),
                    round(650+(.5-v.y)*s.render.resolution_y*scale,1)]
        anchors={}
        for ref in ('U1','U11','U12','J5','U10','J4','J3','U9','U13','U5','U6','U2','J1'):
            shape=bpy.data.objects[ref]
            p=np.asarray([list(shape.matrix_world@Vector(v)) for v in shape.bound_box])
            x,y,_=p.mean(axis=0)
            anchors[ref]=projected(Vector((x,y,p[:,2].max())))
        for ref,xx,yy in [('J2',17.80,2.30),('TP2',36.54,21.03),('TP3',36.54,23.57)]:
            anchors[ref]=projected(unit.matrix_world@Vector((11+xx,57-yy,26.4)))
        (work/'leader-centers.json').write_text(json.dumps(anchors,indent=2))
    elif mode=='cable':
        casing(unit,opened=True,whip_on=False)
        electronics(unit)
        studio((33.5,65,29),(.13,-.36,1),86,scale=.44,lens=86)
    elif mode=='exploded':
        unit.rotation_euler.z=radians(-30)
        casing(unit,whip_on=False,explode=True)
        electronics(unit,(11,57,24.8+65))
        frame(list(s.objects),(.13,-1,.745),92,1.26,foot=min(v.co.z for v in bpy.data.objects['Saddle1'].data.vertices))
    elif mode=='field':
        unit.rotation_euler.z=radians(-24)
        casing(unit,solar=True)
        electronics(unit)
        frame(list(s.objects),(.05,-1,1.87),95,1.1,foot=-6.0)
    render()
if mode not in ('lead','stack'):station()
