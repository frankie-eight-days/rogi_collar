"""Render the project assembly in Cycles from the companion KiCad CLI exports."""
import bpy, sys, csv, math, json, struct, os
from pathlib import Path
from mathutils import Matrix, Vector, Quaternion
import numpy as np

root=Path(__file__).resolve().parents[2]
args=sys.argv[sys.argv.index('--')+1:]
work=Path(args[0]).resolve()
out=Path(args[1]).resolve()
width=int(args[2]) if len(args)>2 else 2400
samples=int(args[3]) if len(args)>3 else 128
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=samples
scene.cycles.use_denoising=True
scene.cycles.max_bounces=7
scene.cycles.diffuse_bounces=3
scene.cycles.glossy_bounces=4
scene.cycles.adaptive_threshold=.015 if width>1600 else .04
scene.cycles.seed=465
scene.render.resolution_percentage=100
scene.render.resolution_x=width
scene.render.resolution_y=round(width*.535)
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.view_settings.exposure=0
scene.render.image_settings.file_format='JPEG' if out.suffix=='.jpg' else 'PNG'
scene.render.image_settings.quality=96
scene.render.filepath=str(out)
scene.render.use_stamp_filename=False
scene.world=bpy.data.worlds.new('North light')
scene.world.use_nodes=True
scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.21,.29,.39,1)
scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.35
# All imported positions are expressed as mm for macro work.
prefs=bpy.context.preferences.addons['cycles'].preferences
engines={d[0] for d in prefs.get_device_types(bpy.context)}
for device in ['METAL','OPTIX','HIP','CUDA']:
    if device not in engines:continue
    prefs.compute_device_type=device
    prefs.refresh_devices()
    if any(d.type==device for d in prefs.devices):
        for d in prefs.devices:d.use=(d.type==device)
        scene.cycles.device='GPU'
        break

def surface(name,col,metal,rough,grain=0,freq=35):
    ma=bpy.data.materials.new(name)
    ma.use_nodes=True
    tree=ma.node_tree
    bs=tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*col,1)
    bs.inputs['Metallic'].default_value=metal
    bs.inputs['Roughness'].default_value=rough
    if grain:
        tex=tree.nodes.new('ShaderNodeTexCoord')
        ns=tree.nodes.new('ShaderNodeTexNoise')
        ns.inputs['Scale'].default_value=freq
        ns.inputs['Detail'].default_value=2.0
        tree.links.new(tex.outputs['Object'],ns.inputs[0])
        bump=tree.nodes.new('ShaderNodeBump')
        bump.inputs['Strength'].default_value=.42
        bump.inputs['Distance'].default_value=grain
        tree.links.new(ns.outputs['Fac'],bump.inputs['Height'])
        tree.links.new(bump.outputs[0],bs.inputs['Normal'])
    if name=='Spring steel':
        band=tree.nodes.new('ShaderNodeVectorMath')
        band.operation='MULTIPLY'
        band.inputs[1].default_value=(.18,1.7,.85)
        tree.links.new(tex.outputs['Object'],band.inputs[0])
        tree.links.new(band.outputs[0],ns.inputs[0])
        bs.inputs['Anisotropic'].default_value=.28
    return ma

def svg_channel(mat,name):
    tree=mat.node_tree
    pic=tree.nodes.new('ShaderNodeTexImage')
    pic.image=bpy.data.images.load(str(work/(name+'.png')),check_existing=True)
    pic.image.colorspace_settings.name='Non-Color'
    pic.extension='EXTEND'
    return pic.outputs[0]

def mix(mat,f,a,b):
    tree=mat.node_tree
    m=tree.nodes.new('ShaderNodeMixRGB')
    tree.links.new(f,m.inputs[0])
    for value,socket in [(a,m.inputs[1]),(b,m.inputs[2])]:
        if isinstance(value,tuple):socket.default_value=(*value,1)
        else:tree.links.new(value,socket)
    return m.outputs[0]

def mask(side):
    mat=surface(side+' · UV cured green',(.01,.08,.03),.08,.34,.003,36)
    t=mat.node_tree
    bs=t.nodes.get('Principled BSDF')
    cu=svg_channel(mat,side+'.Cu')
    silk=svg_channel(mat,side+'.Silkscreen')
    field=mix(mat,cu,(.008,.102,.051),(.003,.029,.021))
    paint=mix(mat,silk,(.86,.89,.82),field)
    t.links.new(paint,bs.inputs['Base Color'])
    bs.inputs['Coat Weight'].default_value=.2
    bs.inputs['Coat Roughness'].default_value=.25
    norm=bs.inputs['Normal'].links[0].from_socket
    for signal,strength in [(cu,.015),(silk,.013)]:
        b=t.nodes.new('ShaderNodeBump')
        b.invert=True
        b.inputs['Strength'].default_value=.55
        b.inputs['Distance'].default_value=strength
        t.links.new(signal,b.inputs['Height'])
        t.links.new(norm,b.inputs['Normal'])
        norm=b.outputs[0]
    t.links.new(norm,bs.inputs['Normal'])
    return mat

tin=surface('Nickel and solder',(.62,.642,.66),.94,.225,.0025)
brass=surface('ENIG',(.95,.565,.113),.94,.245,.002)
copper=surface('Copper',(.77,.27,.083),.96,.25,.002)
resin=surface('Molded package',(.018,.020,.023),.03,.43,.007)
graphite=surface('Ferrite',(.043,.049,.052),.12,.51,.005)
mark=surface('Laser legend',(.39,.397,.378),.13,.41)
brown=surface('Barium titanate',(.37,.202,.105),.05,.385,.002)
white=surface('Alumina',(.78,.749,.631),.02,.376,.003)
black=surface('Thick-film overcoat',(.011,.012,.014),.015,.339,.002)
steel=surface('Spring steel',(.59,.605,.633),.97,.225,.008)
nickel=surface('Nickel lid',(.53,.565,.614),.91,.335,.004)
ivory=surface('Cream ceramic',(.68,.617,.446),.05,.33,.003)
antenna=surface('Antenna glaze',(.013,.211,.46),.12,.26)
epoxy=surface('Edge laminate',(.205,.176,.082),.065,.63,.009,29)
substrate=surface('Module substrate',(.002,.062,.034),.13,.39)
pad=surface('Reflowed pads',(.54,.54,.53),.93,.24,.003)
t=pad.node_tree
solder=mix(pad,svg_channel(pad,'F.Paste'),(.50,.52,.55),(.95,.525,.078))
back=mix(pad,svg_channel(pad,'B.Paste'),(.50,.52,.55),(.95,.525,.078))
xyz=t.nodes.new('ShaderNodeSeparateXYZ')
t.links.new(t.nodes.new('ShaderNodeTexCoord').outputs['Object'],xyz.inputs[0])
above=t.nodes.new('ShaderNodeMath')
above.operation='GREATER_THAN'
t.links.new(xyz.outputs[2],above.inputs[0])
above.inputs[1].default_value=.3
metal=mix(pad,above.outputs[0],back,solder)
t.links.new(metal,t.nodes.get('Principled BSDF').inputs['Base Color'])
pal=[tin,brown,white,black,resin,mark,tin,graphite,ivory,copper,brass,nickel,resin,nickel,
     tin,resin,mark,brass,graphite,nickel,graphite,brass,black,resin,tin,mark,substrate,mark,antenna,
     resin,nickel,brass,resin,graphite,steel,copper,pad,white,white,mask('F'),mask('B'),epoxy]
# Load KiCad's glTF primitives directly. Keep OCCT normals at sharp and round edges.
with (work/'rogi.glb').open('rb') as fd:
    assert fd.read(4)==b'glTF'
    fd.seek(12)
    n,kind=struct.unpack('<II',fd.read(8))
    data=json.loads(fd.read(n))
    n,kind=struct.unpack('<II',fd.read(8))
    raw=fd.read(n)
# Preserve the same finishes after KiCad moved the first occurrence of resin and ink.
pal = [pal[k] for k in [0, 1, 2, 3, 7, 6, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 4, 5, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41]]
# Rev D removes four SST finishes and adds the NDK case, lid and terminals.
ndk = [mesh for mesh in data['meshes'] if mesh.get('name')=='NX2016SA']
if ndk:
    assert {p['material'] for p in ndk[0]['primitives']} == {30,31,32}
    pal = pal[:8] + pal[12:34] + [graphite,steel,brass] + pal[34:]
assert len(data['materials'])==len(pal)
with (root/'hardware/collar/verification/models.csv').open() as f:refs={r['reference']:r for r in csv.DictReader(f)}
assert len(refs)==77
def arr(idx):
    acc=data['accessors'][idx]
    view=data['bufferViews'][acc['bufferView']]
    offset=acc.get('byteOffset',0)+view.get('byteOffset',0)
    n=acc['count']
    if acc['type']=='SCALAR':
        return np.frombuffer(raw,dtype={5123:'<u2',5125:'<u4'}[acc['componentType']],count=n,offset=offset)
    assert acc['type']=='VEC3' and view.get('byteStride',12)==12
    return np.frombuffer(raw,dtype='<f4',count=n*3,offset=offset).reshape((-1,3))

def scatter(name,geo):
    coords=[]; normals=[]; tris=[]; groups=[]; n=0; used=[]
    for p in geo['primitives']:
        assert p['mode']==4
        attr=p['attributes']
        coords.append(arr(attr['POSITION']))
        normals.append(arr(attr['NORMAL']))
        faces=arr(p['indices']).astype('i4').reshape((-1,3))
        tris.append(faces+n)
        n+=len(coords[-1])
        index=p['material']
        mat=pal[index]
        if mat not in used:used.append(mat)
        groups.append(np.full(len(faces),used.index(mat),dtype='i4'))
    points=np.vstack(coords)[:,[0,2,1]]*np.array([1000,-1000,1000],'f4')
    norms=np.vstack(normals)[:,[0,2,1]]*np.array([1,-1,1],'f4')
    faces=np.vstack(tris)
    me=bpy.data.meshes.new(name)
    me.vertices.add(len(points))
    me.vertices.foreach_set('co',points.ravel())
    me.loops.add(faces.size)
    me.loops.foreach_set('vertex_index',faces.ravel())
    me.polygons.add(len(faces))
    me.polygons.foreach_set('loop_start',np.arange(0,faces.size,3,dtype='i4'))
    for ma in used:me.materials.append(ma)
    me.polygons.foreach_set('material_index',np.concatenate(groups))
    me.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
    me.update()
    me.normals_split_custom_set_from_vertices(norms.tolist())
    if name.endswith(('soldermask','pad')):
        uv=me.uv_layers.new(name='CLI plot')
        co=points[:,:2].copy()
        co[:,0]=(co[:,0]+14.5387)/29.083
        co[:,1]=1-(14.25-co[:,1])/28.7782
        uv.data.foreach_set('uv',co[faces.ravel()].ravel())
    return me

def empty(name):
    ob=bpy.data.objects.new(name,None)
    scene.collection.objects.link(ob)
    return ob
a=empty('Front · 77 sites')
b=empty('Back · same assembly')
assembled=set()
for i in data['nodes'][0]['children']:
    node=data['nodes'][i]
    ref=node['name']
    if 'children' in node:
        m=data['nodes'][node['children'][0]]['mesh']
        assembled.add(ref)
        assert ref in refs
    else:
        m=node['mesh']
        ref=data['meshes'][m]['name']
        if ref.endswith('silkscreen'):continue # replace GLB silk with the exact plot
    mesh=scatter(ref,data['meshes'][m])
    x,y,z=node.get('translation',(0,0,0))
    qx,qy,qz,qw=node.get('rotation',(0,0,0,1))
    if ref in refs:
        assert abs(1000*x-float(refs[ref]['x_mm']))<.001 and abs(1000*z+float(refs[ref]['y_mm']))<.001
    for parent in (a,b):
        ob=bpy.data.objects.new(ref,mesh)
        scene.collection.objects.link(ob)
        ob.parent=parent
        ob.location=(x*1000,-z*1000,y*1000)
        ob.rotation_mode='QUATERNION'
        ob.rotation_quaternion=Quaternion((qw,qx,-qz,qy))
assert assembled==set(refs)
print('Confirmed all 77 placement IDs and XY locations',flush=True)
# The paste plot defines every solder footprint. The smooth meniscus is illustrative.
def reflow(side):
    from xml.etree import ElementTree as ET
    v=[];f=[]
    top=side=='F'
    sign=1 if top else -1
    datum=.7692 if top else -.040
    artwork=ET.parse(work/(side+'.Paste.svg'))
    for path in artwork.iter():
        if path.tag.endswith('path'):
            contour=np.array([tuple(map(float,k.split(','))) for k in path.attrib['d'].strip('M Z\n').split()])
            if len(contour)>4 and np.max(abs(contour[-1]-contour[0]))<.0001:contour=contour[:-1]
        elif path.tag.endswith('circle'):
            c=[float(path.get(k)) for k in ('cx','cy','r')]
            t=np.arange(24)*math.pi/12
            contour=np.stack([c[0]+c[2]*np.cos(t),c[1]+c[2]*np.sin(t)],axis=1)
        else:continue
        contour[:,0]-=14.5387
        contour[:,1]=14.25-contour[:,1]
        if len(contour)<3:continue
        lo=contour.min(axis=0)
        hi=contour.max(axis=0)
        center=.5*(lo+hi)
        dims=hi-lo
        if min(dims)<.1:continue
        if np.sum(contour[:,0]*np.roll(contour[:,1],-1)-contour[:,1]*np.roll(contour[:,0],-1))*sign<0:
            contour=contour[::-1]
        start=len(v)
        count=len(contour)
        # Narrow, curved edge highlight. The center lies beneath the termination.
        for j,(margin,rise) in enumerate([(.002,.0002),(.013,.024),(.031,.044),(.065,.057),(.104,.063)]):
            shrink=1-np.minimum(.86,2*margin/dims)
            ring=(contour-center)*shrink+center
            for x0,y0 in ring:v.append((x0,y0,datum+sign*rise))
            if j:
                for k in range(count):
                    a0=start+(j-1)*count+k
                    a1=start+(j-1)*count+(k+1)%count
                    f.append((a0,a1,a1+count,a0+count))
        f.append(tuple(range(len(v)-count,len(v))))
    mesh=bpy.data.meshes.new('Reflow · '+side)
    mesh.from_pydata(v,[],f)
    mesh.materials.append(tin)
    mesh.polygons.foreach_set('use_smooth',np.ones(len(f),dtype=bool))
    mesh.update()
    for parent in (a,b):
        ob=bpy.data.objects.new(mesh.name,mesh)
        scene.collection.objects.link(ob)
        ob.parent=parent
reflow('F')
reflow('B')
a.location=(-15.25,-3.35,3.69)
a.rotation_euler[2]=math.radians(22)
b.location=(15.20,3.45,2.04)
b.rotation_euler=(math.pi,0,math.radians(289))
bpy.ops.mesh.primitive_plane_add(size=1500,location=(0,0,0))
ground=bpy.context.object
ground.data.materials.append(surface('Dark slate',(.014,.021,.031),.08,.49,.05,7))

def aim(ob,point):ob.rotation_euler=(Vector(point)-ob.location).to_track_quat('-Z','Y').to_euler()
def box(name,xyz,at,size,w,col):
    ld=bpy.data.lights.new(name,'AREA')
    ld.shape='RECTANGLE'
    ld.size,ld.size_y=size
    ld.energy=w
    ld.color=col
    obj=bpy.data.objects.new(name,ld)
    scene.collection.objects.link(obj)
    obj.location=xyz
    aim(obj,at)
    return obj

box('Softbox',(-32,-18,43),(-9,0,2),(46,29),29700,(1,.922,.80))
box('Rear strip',(-23,34,22),(0,0,0),(59,6),19900,(.80,.92,1))
box('Soft fill',(41,-9,20),(4,2,0),(25,38),19000,(.635,.79,1))
box('Left edge',(-46,2,8),(-14,0,4),(4,24),9500,(.67,.88,1))
box('Card reflection',(19,43,43),(14,3,2),(10,46),7200,(.85,.92,1))
box('Overhead softbox',(10,8,58),(0,0,0),(19,35),12000,(1,.95,.86))
camera=bpy.data.cameras.new('Macro 69 mm')
cam=bpy.data.objects.new('Camera',camera)
scene.collection.objects.link(cam)
scene.camera=cam
cam.location=(0,-82,104)
aim(cam,(0,-.88,2.6))
camera.lens=69
camera.clip_start=.1
camera.clip_end=5000
camera.dof.use_dof=True
camera.dof.focus_distance=(cam.location-Vector((-0.,-2.,4))).length
camera.dof.aperture_fstop=.044
camera.dof.aperture_blades=9
if os.getenv('ROGI_BLEND'):
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from pack import portable
    portable(os.environ['ROGI_BLEND'])
    scene.render.filepath=str(out)
bpy.ops.render.render(write_still=True)
