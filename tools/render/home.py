"""Render two views of the Rogi Home assembly with Blender 5.2 Cycles.

From the repository root, in a shell with KiCad CLI, librsvg and Blender on PATH:

    d=$(mktemp -d)
    pcb=hardware/home/rogi-home.kicad_pcb
    kicad-cli pcb export glb --force --no-dnp --user-origin 100x100mm \
      --include-tracks --include-pads --include-zones --include-silkscreen \
      --include-soldermask --cut-vias-in-body -o "$d/home.glb" "$pcb"
    kicad-cli pcb export svg --layers F.Cu --mode-single --page-size-mode 2 \
      --drill-shape-opt 0 --black-and-white --exclude-drawing-sheet -o "$d/cu.svg" "$pcb"
    rsvg-convert -w 3000 -b white -o "$d/cu.png" "$d/cu.svg"
    blender -b --factory-startup --python-exit-code 1 --python tools/render/home.py -- \
      "$d" docs/home/home-assembly.jpg 2400 96

FreeCAD print meshes are posed in their assembled orientations. Stock screws,
whip, cell and brass jack illustrate the fit envelopes. The antenna is shown
on the closed unit only. Harnesses are omitted. Refer to the CAD for fit.
"""
import bpy, json, math, struct, sys
import numpy as np
from mathutils import Vector, Quaternion
from pathlib import Path
from math import cos, sin, pi, radians

D=Path(__file__).resolve().parents[2]/'mechanical'/'home'
spec=json.loads((D/'interfaces.json').read_text())
W,H,Z=spec['body']; X,Y,seat=spec['pcb_origin']
pw,ph,thick=spec['pcb']
args=sys.argv[sys.argv.index('--')+1:]
work,out=map(lambda x: Path(x).resolve(),args[:2])
width,quality=map(int,args[2:4])
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES'
s.cycles.samples=quality
s.cycles.seed=24
s.cycles.max_bounces=9
s.cycles.transmission_bounces=6
s.cycles.diffuse_bounces=3
s.cycles.glossy_bounces=4
s.cycles.use_denoising=True
s.cycles.adaptive_threshold=.013 if width>1300 else .04
s.render.resolution_percentage=100
s.render.resolution_x=width
s.render.resolution_y=round(width*.678)
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.render.image_settings.file_format='JPEG' if out.suffix=='.jpg' else 'PNG'
s.render.image_settings.quality=96
s.render.use_stamp=False
s.render.filepath=str(out)
s.world=bpy.data.worlds.new('North skylight')
s.world.use_nodes=True
sky=s.world.node_tree.nodes.get('Background')
sky.inputs[0].default_value=(.36,.46,.60,1)
sky.inputs[1].default_value=.24
prefs=bpy.context.preferences.addons['cycles'].preferences
for engine in ['METAL','OPTIX','HIP','CUDA']:
    if engine in {d[0] for d in prefs.get_device_types(bpy.context)}:
        prefs.compute_device_type=engine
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
    normal=bump(noise.outputs['Fac'],grain,.54)
    if printed:
        axis=t.nodes.new('ShaderNodeSeparateXYZ')
        t.links.new(tex,axis.inputs[0])
        scale=t.nodes.new('ShaderNodeMath');scale.operation='MULTIPLY'
        scale.inputs[1].default_value=2*pi/.12
        t.links.new(axis.outputs['Z'],scale.inputs[0])
        wave=t.nodes.new('ShaderNodeMath');wave.operation='SINE'
        t.links.new(scale.outputs[0],wave.inputs[0])
        normal=bump(wave.outputs[0],.023,.31,normal)
        # Short-range occlusion darkens the floor of the 0.43 mm engraving.
        ao=t.nodes.new('ShaderNodeAmbientOcclusion')
        ao.only_local=True;ao.samples=5
        ao.inputs['Distance'].default_value=1.7
        ao.inputs['Color'].default_value=(*color,1)
        t.links.new(ao.outputs['Color'],bs.inputs['Base Color'])
    t.links.new(normal,bs.inputs['Normal'])
    return m
sea=finish('Deep teal • tray',(.008,.121,.125),.435,0,.026,6,True)
flax=finish('Birch • face down on PEI',(.78,.703,.576),.47,0,.068,6.7,True)
steel=finish('Brushed fasteners',(.53,.56,.59),.27,.94,.006)
gold=finish('Gold plated brass',(.88,.492,.114),.264,.97,.005)
ptfe=finish('PTFE',(.74,.73,.66),.37)
black=finish('Shadow',(.004,.005,.006),.62)
tin=finish('Bright terminations',(.58,.59,.59),.26,.94,.002)
solder=finish('Reflow',(.44,.46,.47),.26,.93,.003)
fr4=finish('Epoxy and glass',(.19,.15,.073),.59)
ink=finish('Legend',(.80,.84,.72),.46)
mask=finish('Solder mask',(.008,.119,.055),.36,.05,.005,27)

def obj(name,data=None):
    ob=bpy.data.objects.new(name,data);s.collection.objects.link(ob)
    return ob
def bevel(ob,w,n=3):
    m=ob.modifiers.new('Edge glint','BEVEL')
    m.limit_method='ANGLE';m.angle_limit=.42;m.width=w;m.segments=n
    m.harden_normals=True
    return ob
def pose(o,parent,xyz=(0,0,0),rot=(0,0,0)):
    o.parent=parent;o.location=xyz;o.rotation_euler=rot
    return o
def shot(name,center,ang):
    o=obj(name);o.rotation_euler.z=radians(ang)
    o.location=Vector(center)-o.rotation_euler.to_matrix()@Vector((W/2,H/2,0))
    return o
left=shot('Assembled',(-42,9,0),-54)
right=shot('Cover removed',(19,-26,0),-50)
def shell(name,material,parent,flip=False):
    bpy.ops.wm.stl_import(filepath=str(D/(name+'.stl')))
    o=bpy.context.object
    if name=='tray':assert abs(o.dimensions.x-W)<.01 and abs(o.dimensions.y-(H+6.4))<.01
    if name=='cover':assert abs(o.dimensions.x-spec['outer_with_lip_and_tether'][0])<.01
    o.data.materials.append(material)
    bevel(o,.035)
    return pose(o,parent,(0,H,Z) if flip else (0,0,0),(pi if flip else 0,0,0))
foil=finish('Protected pack envelope',(.275,.298,.317),.53,.33,.012)
deck=finish('Insulating deck',(.021,.164,.153),.53,.02,.023,7,True)
for unit in (left,right):
    shell('tray',sea,unit)
    shell('deck',deck,unit).location.z=spec['deck_bottom']
    shell('pack-gauge',foil,unit).location.z=spec['pack_origin_cad'][2]
shell('cover',flax,left,True)

def cylinder(parent,loc,r,h,material,seg=88,turn=False,rim=.045):
    bpy.ops.mesh.primitive_cylinder_add(vertices=seg,radius=r,depth=h)
    ob=bpy.context.object;ob.data.materials.append(material)
    for f in ob.data.polygons:f.use_smooth=seg>12 and abs(f.normal.z)<.1
    if rim:bevel(ob,rim)
    return pose(ob,parent,loc,(-pi/2 if turn else 0,0,0))
def screw():
    # A generic cross recess within the fastener's round seat.
    shaft=cylinder(None,(0,0,0),2.6,1.7,steel,rim=.38)
    bpy.context.view_layer.objects.active=shaft
    bpy.ops.object.modifier_apply(modifier=shaft.modifiers[0].name)
    for x,y in ((1.51,.344),(.344,1.51)):
        bpy.ops.mesh.primitive_cube_add(size=2,location=(0,0,.68))
        tool=bpy.context.object;tool.scale=(x,y,.66)
        op=shaft.modifiers.new('Driver','BOOLEAN')
        op.operation='DIFFERENCE';op.solver='EXACT';op.object=tool
        bpy.context.view_layer.objects.active=shaft
        bpy.ops.object.modifier_apply(modifier=op.name)
        bpy.data.objects.remove(tool,do_unlink=True)
    mesh=shaft.data;bpy.data.objects.remove(shaft,do_unlink=True)
    return mesh
head=screw()
for (x,y),yaw in zip(spec['closure_centers_cad'],(58,8,36,-7)):
    pose(bevel(obj('Lid bolt',head),.073),left,(x,y,Z-.45),(0,0,radians(yaw)))
    cylinder(left,(x,y,Z-5.3),1.25,8,steel)
for (x,y),yaw in zip(spec['clamp_centers'],(13,-5,22,42)):
    x+=X;y=H-Y-y
    for unit in (left,right):
        pose(bevel(obj('Board bolt',head),.073),unit,(x,y,seat+thick+.85),(0,0,radians(yaw)))
        cylinder(unit,(x,y,seat+thick-3),1.25,6,steel)
pipe=finish('Clear acrylic',(.935,.983,.98),.16,0,.001)
lens=pipe.node_tree.nodes.get('Principled BSDF')
lens.inputs['Transmission Weight'].default_value=.97
lens.inputs['IOR'].default_value=1.49
for entry in ['rx_led_center_pcb','tx_led_center_pcb']:
    x,y=spec[entry]
    ht=spec['light_rod_length']
    cylinder(left,(X+x,H-Y-y,Z-ht/2),spec['light_rod_dia']/2,ht,pipe,64,False,.10)
rubber=finish('Antenna radome',(.012,.015,.019),.46,.045,.025,8)
grip=finish('Knurled ferrule',(.017,.021,.026),.355,.12,.017,14)
def sma(parent):
    x,z=spec['antenna_center_xz']
    # Flats and mating detail are rendered inside the 10 and 6.35 mm envelopes.
    cylinder(parent,(x,H-7.405,z),5,9.99,gold,6,True,.16)
    cylinder(parent,(x,H-1,z),3.165,6,gold,88,True)
    cylinder(parent,(x,H+.36,z),4.99,.72,gold,96,True,.11)
    cylinder(parent,(x,H+2.08,z),5,2.78,gold,6,True,.15)
    verts=[];faces=[]
    n=80
    for j in range(81):
        for i in range(n):
            t=2*pi*i/n;h=6.12*j/80
            r=3.14-.26*min(1,abs(((h/.706-i/n)%1)-.5)*2.55)
            verts.append((x+r*cos(t),H+3.46+h,z+r*sin(t)))
            if j:
                a=(j-1)*n+i;b=(j-1)*n+(i+1)%n
                faces.append((a,a+n,b+n,b))
    mesh=bpy.data.meshes.new('Thread');mesh.from_pydata(verts,[],faces)
    mesh.materials.append(gold);mesh.update()
    for f in mesh.polygons:f.use_smooth=True
    obj('SMA thread',mesh).parent=parent
    cylinder(parent,(x,H+9.32,z),3.03,.52,gold,88,True)
    cylinder(parent,(x,H+9.575,z),2.37,.012,ptfe,88,True,0)
    cylinder(parent,(x,H+9.582,z),.67,.01,gold,88,True,0)
    cylinder(parent,(x,H+9.588,z),.41,.01,black,88,True,0)
for unit in (left,right):sma(unit)
# Nominal rubber whip envelope used by the collision model. Stock hardware
# finish and grip pattern are illustrative, including the shallow mould lines.
x,z=spec['antenna_center_xz']
cylinder(left,(x,H+9.5,z),5.15,12,grip,96,True,.36)
for i in range(8):cylinder(left,(x,H+4.75+.65*i,z),5.3,.34,rubber,96,True,.08)
cylinder(left,(x,H+60.45,z),3.6,90,rubber,96,True,1.65)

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
            cx,cy,_=pos.mean(0);tx,ty=spec['swd_center_pcb']
            if abs(cx-tx)<2.1 and abs(-cy-ty)<1.6:mat=gold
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
        lift=seat+.5*(thick-float(extent[2]))-float(points[:,2].min())
    x,y,z=node.get('translation',(0,0,0))
    qx,qy,qz,qw=node.get('rotation',(0,0,0,1))
    if 'children' in node:parts[ref]=(x*1000,z*1000)
    for unit in (left,right):
        ob=obj(ref,mesh);ob.parent=unit;ob.location=(x*1000,-z*1000,y*1000)
        populated.append(ob)
        ob.rotation_mode='QUATERNION';ob.rotation_quaternion=Quaternion((qw,qx,-qz,qy))
    if ref=='U1':
        # White IPEX dielectric on Ebyte's STEP must land in the same
        # quadrant as the top-view pin diagram rotated 180 degrees.
        socket=[stream(g['attributes']['POSITION']) for g in glb['meshes'][m]['primitives']
                if min(glb['materials'][g['material']]['pbrMetallicRoughness']['baseColorFactor'][:3])>.97]
        pts=np.vstack(socket)
        center=Vector((pts.max(0)+pts.min(0))*500)
        port=ob.rotation_quaternion@center+ob.location
        assert port.x>parts[ref][0]+3 and -port.y<parts[ref][1]-6,port
        print('IPEX housing center from board datum',round(port.x,3),round(-port.y,3))
    if ref=='J1':
        front=points@np.array(ob.rotation_quaternion.to_matrix()).T
        reach=ph+front[:,1].min()+ob.location.y
        assert abs(parts[ref][0]-spec['usb_center_pcb'][0])<.05 and abs(reach+.9)<.05,reach
        print('USB shell overhang',round(-reach,3))
assert set(parts)=={ref+str(i) for ref,n in [('C',15),('D',3),('F',1),('L',1),
                     ('R',11),('U',6),('SW',1)] for i in range(1,n+1)}|{'J1','J3','J4'}
for key,param in [('U1','module_center_pcb'),('D1','rx_led_center_pcb'),('D3','tx_led_center_pcb'),('SW1','switch_center_pcb'),('J3','j3_solar_center_pcb'),('J4','j4_battery_center_pcb')]:
    assert np.allclose(parts[key],spec[param])
print('Validated',len(parts),'model identities, interface positions and board Z datum',round(lift,4),flush=True)
for ob in populated:ob.location+=Vector((X,H-Y,lift))

bpy.ops.mesh.primitive_plane_add(size=1500,location=(0,0,-.006))
ground=bpy.context.object
ground.data.materials.append(finish('Basalt',(.017,.022,.034),.55,.065,.063,3.3))
def aim(ob,target):
    ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
def light(name,xyz,target,wh,power,color):
    data=bpy.data.lights.new(name,'AREA')
    data.shape='RECTANGLE';data.size,data.size_y=wh
    data.energy=power;data.color=color
    o=obj(name,data);o.location=xyz;aim(o,target)
light('North window',(-118,-58,117),(-22,0,11),(89,68),208000,(1,.907,.80))
light('Side strip',(-125,88,65),(-22,1,11),(103,12),149000,(.74,.874,1))
light('Cold rim',(20,118,98),(34,0,8),(107,22),152000,(.58,.76,1))
light('PCB fill',(76,-34,132),(34,0,10),(53,37),121000,(1,.95,.85))
light('Rake',(162,-53,45),(19,0,7),(28,82),72000,(.73,.89,1))
light('Front bounce',(-22,-143,43),(-24,0,7),(66,21),64000,(.72,.88,1))
cam=obj('Medium format',bpy.data.cameras.new('76 mm'))
cam.location=(7,-267,379)
aim(cam,(4,15,17))
cam.data.lens=76;cam.data.clip_start=.1;cam.data.clip_end=5000
s.camera=cam
bpy.ops.render.render(write_still=True)
